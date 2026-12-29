# -*- coding: utf-8 -*-
"""答案区补抽：只补 answer，不改 stem，不动题块。

场景：卷名含 答案/解析 的卷，题干解析正常、但整卷 answer_count=0。
做法：重抽文本 → detect_answer_start 找答案区 → 用 parser 现成的答案合并函数
      （compact/block/table/inline_key）按 seq 回填 → 校验后写库。

用法：
  python _ans_zone_fill.py --preview 6        # 抽样预演，不写库
  python _ans_zone_fill.py --vols 5328,5218   # 指定卷预演
  python _ans_zone_fill.py --apply            # 全量写库（自动备份 _ans_zone_bak）
"""
import argparse
import collections
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, 'data', 'app.db')
MEDIA = os.path.join(ROOT, 'data', 'media')


def qtype_of(stem, opts):
    if isinstance(opts, list) and len(opts) >= 4 and re.search(u'A\\.|A．|A、|（A）', stem or ''):
        return 'choice'
    if isinstance(opts, list) and len(opts) >= 2:
        return 'choice'
    return 'fill'


def load(conn, rid):
    rows = conn.execute("SELECT id,seq,stem,options,answer,qtype FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq", (rid,)).fetchall()
    qs = []
    for r in rows:
        try:
            o = json.loads(r['options'] or '[]')
        except Exception:
            o = []
        qt = r['qtype'] or qtype_of(r['stem'], o)
        qs.append({'id': r['id'], 'seq': r['seq'], '_num': int(r['seq'] or 0), '_sec': 1,
                   'stem': r['stem'] or '', 'options': r['options'] or '[]', 'answer': '',
                   'analysis': '', 'qtype': qt, 'points': None})
    return qs


def clean_ans(a, nxt, qt):
    """清掉「参考答案：」前缀、截掉串进来的下一题编号，再按题型校验。"""
    a = (a or '').strip()
    a = re.sub(u'^\\s*参考答案\\s*[：:]?\\s*', '', a)
    a = re.sub(u'^\\s*答案\\s*[：:]\\s*', '', a)
    if nxt:
        m = re.search(u'(?<![0-9])%d\\s*[.、．]\\s*(?![0-9])' % nxt, a)
        if m:
            a = a[:m.start()]
    a = a.strip(' \u3000、，,。；;：:')
    if not a:
        return ''
    if qt in ('choice', 'multi'):
        return a if re.fullmatch(u'[A-D](\\s*[A-D])*', a) else ''
    if len(a) <= 2 and not re.search(u'[A-D0-9]', a):
        return ''
    return a


def fill_volume(conn, rid, preview=False):
    row = conn.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
    if not row:
        return None
    import textkit
    import parser as P
    md = os.path.join(MEDIA, str(rid))
    os.makedirs(md, exist_ok=True)
    try:
        lines = textkit.extract_text_lines(row['path'], md, 'az%d' % rid)[0]
    except Exception as e:
        return ('extract_fail', str(e), [])
    lines = [x for x in lines if x and x.strip()]
    ai = P.detect_answer_start(lines)
    if ai is None:
        return ('no_zone', '未找到答案区起点', [])
    ans_lines = lines[ai:]
    if len(ans_lines) < 3:
        return ('zone_short', '答案区过短', [])
    qs = load(conn, rid)
    if not qs:
        return ('no_q', '无在池题', [])
    got = {}
    for fn, kw in (('_merge_compact_answers', {}), ('_merge_table_answers', {}),
                   ('_merge_inline_key_answers', {}), ('_merge_block_answers', {'loose': True})):
        try:
            getattr(P, fn)(qs, ans_lines, **kw)
        except Exception:
            pass
        for q in qs:
            if q.get('answer') and q['id'] not in got:
                a2 = clean_ans(q['answer'], q['_num'] + 1, q['qtype'])
                if a2:
                    got[q['id']] = a2
    for q in qs:
        if q['id'] in got:
            q['answer'] = got[q['id']]
    return ('ok', '%d/%d 有答案' % (len(got), len(qs)), [(q['id'], q['seq'], q['stem'][:40], q['answer'][:60]) for q in qs if q.get('answer')])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--preview', type=int, default=0)
    ap.add_argument('--vols', default='')
    a = ap.parse_args()
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    if a.vols:
        ids = [int(x) for x in a.vols.split(',') if x.strip()]
    else:
        f = os.path.join(ROOT, 'data', 'export', '_real_paper_noans.txt')
        ids = [int(x) for x in open(f).read().split()]
    if a.preview and not a.vols:
        ids = ids[:a.preview]
    print('待处理 %d 卷' % len(ids))
    stat = collections.Counter()
    done = []
    for rid in ids:
        r = fill_volume(conn, rid, preview=not a.apply)
        if not r:
            stat['missing'] += 1
            continue
        st, msg, items = r
        stat[st] += 1
        if st == 'ok':
            done.append((rid, msg, items))
            if a.preview or a.vols:
                print('--- 卷%d %s' % (rid, msg))
                for it in items[:6]:
                    print('    q%d seq%s %r -> %r' % (it[0], it[1], it[2], it[3]))
    print('结果:', dict(stat), '可补卷', len(done))
    if a.apply and done:
        conn.execute("""CREATE TABLE IF NOT EXISTS _ans_zone_bak AS
            SELECT q.id qid,q.resource_id rid,q.answer,datetime('now') at FROM questions q WHERE 0""")
        nset = 0
        for rid, msg, items in done:
            for qid, seq, stem, ans in items:
                conn.execute("INSERT INTO _ans_zone_bak(qid,rid,answer,at) SELECT id,resource_id,answer,datetime('now') FROM questions WHERE id=?", (qid,))
                conn.execute("UPDATE questions SET answer=? WHERE id=?", (ans, qid))
                nset += 1
        conn.commit()
        print('已写答案 %d 条' % nset)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
