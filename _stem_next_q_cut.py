# -*- coding: utf-8 -*-
"""题干吞进下一题：在第一个「\\n 数字．」下一题起点截断题干。
判据与 qa.c_stem_next_q 一致（位置≥60、编号≠seq、1..200）；语文/英语 sev2（材料合并）不截。
用法: python _stem_next_q_cut.py [--preview N] [--apply]
"""
import argparse, csv, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干吞下一题处置台账_20261212.csv'
NEXT_Q = re.compile(r"\n\s*(\d{1,3})\s*[．.、]\s*(?=[^\d\n])")


def flat(s):
    return re.sub(r'[\s\u3000]', '', s or '')


def find_cut(stem, seq):
    for m in NEXT_Q.finditer(stem or ''):
        if m.start() < 60:
            continue
        n = m.group(1)
        try:
            iv = int(n)
        except ValueError:
            continue
        if str(n) == str(seq) or not (0 < iv <= 200):
            continue
        return m.start(), n
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    subj = {r[0]: r[1] or '' for r in c.execute("SELECT id,subject FROM resources")}
    todo, short, skip_sub, outpool = [], [], 0, []
    LED = re.compile(u'\\d{1,3}\\s*[、．.]\\s*[A-E]')
    for r in c.execute("SELECT id,resource_id,seq,stem FROM questions WHERE pickable=1"):
        s = r['stem'] or ''
        pos, n = find_cut(s, r['seq'])
        if pos is None:
            continue
        sj = subj.get(r['resource_id'], '')
        if re.search(u'语文|英语', sj):
            skip_sub += 1
            continue
        head = s[:pos].rstrip()
        if len(flat(head)) < 12:
            short.append((r['id'], r['resource_id'], r['seq'], s, head))
            continue
        if len(LED.findall(head)) >= 2:
            outpool.append((r['id'], r['resource_id'], r['seq'], sj, n, s, head))
            continue
        todo.append((r['id'], r['resource_id'], r['seq'], sj, n, s, head))
        if a.preview and len(todo) <= a.preview:
            print('=' * 76)
            print('q%d 卷%s seq%s 学科%s 在 %d 字处接第%s题' % (r['id'], r['resource_id'], r['seq'], sj, pos, n))
            print('  截后 %r' % head[-80:])
            print('  被截 %r' % s[pos:pos + 100])
    print('可截断 %d  截后过短 %d  语英跳过 %d  题干是答案串(出池) %d' % (len(todo), len(short), skip_sub, len(outpool)))
    if a.apply and (todo or outpool):
        c.execute("CREATE TABLE IF NOT EXISTS _stem_nextq_bak(id INTEGER PRIMARY KEY,stem TEXT,at TEXT)")
        c.executemany("INSERT OR REPLACE INTO _stem_nextq_bak VALUES(?,?,datetime('now'))",
                      [[t[0], t[5]] for t in todo] + [[t[0], t[5]] for t in outpool])
        c.execute("CREATE TABLE IF NOT EXISTS _stem_nextq_out_bak(id INTEGER PRIMARY KEY,stem TEXT,at TEXT)")
        c.executemany("INSERT OR REPLACE INTO _stem_nextq_out_bak VALUES(?,?,datetime('now'))",
                      [[t[0], t[5]] for t in outpool])
        for qid, rid, seq, sj, n, old, head in todo:
            c.execute("UPDATE questions SET stem=? WHERE id=?", (head, qid))
        subj_cols = [d[1] for d in c.execute("PRAGMA table_info(questions)")]
        has_reason = 'pickable_reason' in subj_cols
        for qid, rid, seq, sj, n, old, head in outpool:
            if has_reason:
                c.execute("UPDATE questions SET stem=?, pickable=0, pickable_reason='stem_is_answer_key' WHERE id=?", (head, qid))
            else:
                c.execute("UPDATE questions SET stem=?, pickable=0 WHERE id=?", (head, qid))
        c.execute("UPDATE quality_flags SET active=0 WHERE flag='stem_next_q' AND qid IN (SELECT id FROM _stem_nextq_bak)")
        c.commit()
        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['题ID', '卷ID', 'seq', '学科', '处置', '截断点接第N题', '原题干', '截后题干'])
            for t in todo:
                w.writerow([t[0], t[1], t[2], t[3], '截断', t[4], t[5][:200], t[6][:200]])
            for t in outpool:
                w.writerow([t[0], t[1], t[2], t[3], '出池(题干是答案串)', t[4], t[5][:200], t[6][:200]])
        print('已截断 %d 条，出池 %d 条，台账 -> %s' % (len(todo), len(outpool), OUT))


main()
