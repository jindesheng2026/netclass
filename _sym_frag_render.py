# -*- coding: utf-8 -*-
"""纯符号残片 目视核对：逐条定位原卷题块渲染，统计成功/失败。
判据：题干无汉字、无问号/等号/括号，仅数字·冒号·下划线·斜杠·顿号·点·逗号·单字母单位。
用法：python _sym_frag_render.py [--limit N] [--offset N] [--out json路径]
"""
import os, sys, re, json, sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import review_kit as rk

PURE = re.compile(u'^[0-9０-９:：/／_—\\-．.、,，NnMmJjKkWgG%]+$')


def flat(s):
    return re.sub(u'[\s\u3000]', u'', s or u'')


def collect():
    c = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'), timeout=60)
    c.row_factory = sqlite3.Row
    out = []
    for r in c.execute("SELECT id,resource_id,seq,src_seq,stem,qtype,options,answer,images,analysis FROM questions WHERE pickable=1"):
        s = flat(r['stem'])
        if not s or len(s) > 30:
            continue
        if re.search(u'[\u4e00-\u9fff]', s):
            continue
        if not PURE.match(s):
            continue
        if not re.search(u'[0-9０-９_/／]', s):
            continue
        if re.match(u'[0-9０-９]{1,2}[．.]$', s):
            continue
        out.append(dict(r))
    c.close()
    return out


def kind(s):
    s = flat(s)
    if re.fullmatch(u'[_—]+', s) or re.fullmatch(u'[_—/／]+', s):
        return u'纯下划线/斜杠'
    if re.fullmatch(u'[0-9]+', s):
        return u'纯数字串'
    if re.search(u'[：:]', s) and not re.search(u'[．.]', s):
        return u'比例/时间串'
    if re.fullmatch(u'[0-9０-９,，、．.\s]+', s):
        return u'数值串'
    if re.search(u'[NnMmJjKkGg%]', s):
        return u'带单位串'
    return u'其它'


def main():
    args = sys.argv[1:]
    limit = 10**9
    offset = 0
    outp = os.path.join(BASE, 'data', 'export', '_sym_frag_state.json')
    if '--limit' in args:
        limit = int(args[args.index('--limit') + 1])
    if '--offset' in args:
        offset = int(args[args.index('--offset') + 1])
    if '--out' in args:
        outp = args[args.index('--out') + 1]
    rows = collect()
    print('命中 %d 条' % len(rows))
    done = {}
    if offset and os.path.exists(outp):
        done = json.load(open(outp, encoding='utf-8'))
    todo = rows[offset:offset + limit]
    for i, q in enumerate(todo):
        rid = q['resource_id']
        box = rk.locate_box(q)
        fn = rk.render_crop(rid, q)
        rec = {'id': q['id'], 'rid': rid, 'seq': q['seq'], 'src_seq': q['src_seq'],
               'stem': q['stem'], 'qtype': q['qtype'], 'kind': kind(q['stem']),
               'box': box if not box else {'page': box['page'], 'how': box['how']},
               'img': fn, 'ok': bool(fn)}
        if not fn and box:
            pg = rk.render_page(rid, box['page'])
            rec['page_img'] = pg
        done[str(q['id'])] = rec
        print('[%d/%d] q%s 卷%s %s -> %s' % (offset + i + 1, len(rows), q['id'], rid,
                                            rec['kind'],
                                            fn or ('page %s' % rec.get('page_img'))))
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    json.dump(done, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ok = sum(1 for v in done.values() if v['ok'])
    print('总计 %d 条，已裁出题块 %d，失败 %d' % (len(done), ok, len(done) - ok))


if __name__ == '__main__':
    main()
