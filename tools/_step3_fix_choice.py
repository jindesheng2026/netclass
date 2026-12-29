# -*- coding: utf-8 -*-
"""回滚 choice 题上的文字答案（选择题答案只能是 A-E）"""
import sqlite3, gzip, json, re, glob, os
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=180); con.row_factory = sqlite3.Row
ids = []
for p in sorted(glob.glob(r"E:\jin\netclass\data\backup\_ansfill_b*_20261206_*.jsonl.gz")):
    with gzip.open(p, 'rt', encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            if d.get('qtype') == 'choice':
                ids.append(d['id'])
print("备份里 choice 题：", len(ids))
bad = []
for qid in ids:
    r = con.execute("select answer from questions where id=?", (qid,)).fetchone()
    if not r: continue
    v = (r['answer'] or '').strip()
    if v and not re.fullmatch(r'[A-Ea-e]{1,4}', v):
        bad.append(qid)
print("其中答案非纯字母：", len(bad))
with con:
    con.executemany("UPDATE questions SET answer='', has_answer=0 WHERE id=?", [(i,) for i in bad])
print("已回滚", len(bad), "题")
con.close()
