# -*- coding: utf-8 -*-
"""把参考答案回填到空白卷（按题号对齐）

用法:
  python tools/fill_answers_from_key.py <目标卷id> <答案卷id> [--write]
  答案卷是纯答案文件（answer_only）→ 从抽取文本按题号切块
  python tools/fill_answers_from_key.py <目标卷id> table:<源卷id> [--write]
  源卷题目已入库 → 直接按 seq 取 answer
不带 --write 只打印对照，不写库。
"""
import os, re, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
NUM = re.compile(r'^\s*(\d{1,3})\s*[．、.]\s*(?!\d)')
BAD = re.compile(r'^(注意事项|答题前|本试卷|考生|说明|深圳市|一、|二、|三、|四、|五、|第[一二三四五六七八九十]+)')


STEM_HINT = re.compile(r'（\s*）|\(\s*\)|（\d+分）|^\s*(请|下列|根据|阅读|某|小|如|我们|同学)')


def looks_like_stem(s):
    return bool(STEM_HINT.search(s[:60]))


def map_from_text(rid, replace=False):
    import textkit
    db = sqlite3.connect('data/app.db'); db.row_factory = sqlite3.Row
    r = db.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
    tmp = os.path.join('data', '_peek', str(rid)); os.makedirs(tmp, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], tmp, 'ky')
    out, cur = {}, None
    for ln in lines:
        m = NUM.match(ln)
        if m:
            n = int(m.group(1))
            if 1 <= n <= 60:
                head = NUM.sub('', ln).strip()
                if not head:                      # 「7．」这种空题号，等下一行
                    cur = n; out.setdefault(n, '')
                    continue
                if n not in out:                  # 第一次出现：题干
                    out[n] = head; cur = n
                elif replace:                     # 解析卷「题干轮 + 答案轮」：答案轮覆盖
                    out[n] = head; cur = n
                else:
                    out[n] = (out[n] + '\n' + head).strip(); cur = n
                continue
        if cur and ln.strip() and not BAD.match(ln.strip()):
            out[cur] = (out[cur] + '\n' + ln.strip()).strip()
    if replace:                                   # 答案轮兜底：像题干的块不算答案
        out = {k: v for k, v in out.items() if v and not looks_like_stem(v)}
    return out


def map_from_table(rid):
    db = sqlite3.connect('data/app.db'); db.row_factory = sqlite3.Row
    return {r['seq']: (r['answer'] or '') for r in
            db.execute('SELECT seq,answer FROM questions WHERE resource_id=? ORDER BY seq', (rid,))}


def stem_key(s):
    s = re.sub(r'【IMG:[^】]*】', '', s or '')
    s = re.sub(r'[\s　（）()【】“”"\',，。．.、；;：:]', '', s)
    return s[:18]


def map_from_stem(rid):
    """解析卷切题错位、题号对不上时，用题干文字对齐"""
    db = sqlite3.connect('data/app.db'); db.row_factory = sqlite3.Row
    d = {}
    for r in db.execute('SELECT seq,stem,COALESCE(answer,"") a FROM questions WHERE resource_id=?', (rid,)):
        k = stem_key(r['stem'])
        if k and (r['a'] or '').strip():
            d[k] = (r['a'] or '').strip()
    return d


def main():
    tgt = int(sys.argv[1]); src_arg = sys.argv[2]
    write = '--write' in sys.argv
    replace = '--replace' in sys.argv
    amap = (map_from_table(int(src_arg.split(':')[1])) if src_arg.startswith('table:')
            else map_from_stem(int(src_arg.split(':')[1])) if src_arg.startswith('stem:')
            else map_from_text(int(src_arg), replace))
    by_stem = src_arg.startswith('stem:')

    db = sqlite3.connect('data/app.db'); db.row_factory = sqlite3.Row
    tname = db.execute('SELECT name FROM resources WHERE id=?', (tgt,)).fetchone()[0]
    print('目标：%s' % tname)
    print('答案源命中题号：%d 个（最大 %s）' % (len(amap), max(amap) if amap else '-'))

    rows = db.execute('SELECT seq,stem,COALESCE(answer,"") a FROM questions WHERE resource_id=? ORDER BY seq', (tgt,)).fetchall()
    hit = 0; upd = []
    for r in rows:
        a = ((amap.get(stem_key(r['stem'])) if by_stem else amap.get(r['seq'])) or '').strip()
        ok = bool(a) and len(a) >= 1
        if ok:
            hit += 1; upd.append((a[:2000], r['seq']))
        print('%2d %s 题干:%-22s 答案:%s' % (r['seq'], '√' if ok else '×',
              (r['stem'] or '')[:20].replace('\n', ' '), a[:56].replace('\n', ' / ')))
    print('可回填 %d/%d 题' % (hit, len(rows)))

    if write and upd:
        db.executemany('UPDATE questions SET answer=?, has_answer=1 WHERE resource_id=? AND seq=?',
                       [(a, tgt, s) for a, s in upd])
        db.execute("""UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions q
                      WHERE q.resource_id=resources.id AND COALESCE(q.answer,'')<>'') WHERE id=?""", (tgt,))
        db.commit()
        print('已写入', len(upd), '题')


if __name__ == '__main__':
    main()
