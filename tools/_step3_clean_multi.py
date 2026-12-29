# -*- coding: utf-8 -*-
"""清理：解析里含多个答案标记（混入后续练习题）的回填题"""
import sqlite3, gzip, json, re
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=180); con.row_factory = sqlite3.Row
bad = []
for p, marks in ((r"E:\jin\netclass\data\backup\_ansfill_b1_20261206_103540.jsonl.gz", ('【答案】','故答案为','答案为')),
                 (None, ('答：','答:'))):
    pass
import glob
p1 = r"E:\jin\netclass\data\backup\_ansfill_b1_20261206_103540.jsonl.gz"
p2 = glob.glob(r"E:\jin\netclass\data\backup\_ansfill_b2_*.jsonl.gz")[0]
def load(p):
    with gzip.open(p, 'rt', encoding='utf-8') as f:
        return [json.loads(l)['id'] for l in f]
ids1, ids2 = load(p1), load(p2)
print("批1", len(ids1), "批2", len(ids2))
stat = {}
for tag, ids, marks in (('b1', ids1, ('【答案】','故答案为','答案为','答案为')),
                        ('b2', ids2, ('答：','答:'))):
    n = 0
    for qid in ids:
        r = con.execute("select analysis from questions where id=?", (qid,)).fetchone()
        t = (r['analysis'] or '') if r else ''
        cnt = sum(t.count(m) for m in marks)
        if cnt >= 2:
            bad.append(qid); n += 1
    print("%s 含多个标记 %d 题" % (tag, n))
if bad:
    with con:
        con.executemany("UPDATE questions SET answer='', has_answer=0 WHERE id=?", [(i,) for i in bad])
    print("已回滚", len(bad))
con.close()
