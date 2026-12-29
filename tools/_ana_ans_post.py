# -*- coding: utf-8 -*-
"""写库后逐条复核：备份 old/new 与库内现值比对 + 抽样渲染"""
import os, sqlite3, json, random
os.chdir(r"E:\jin\netclass")
bk = json.load(open(r"data\backup\解析抽答案_20261207_220850.json", encoding="utf-8"))
recs = bk if isinstance(bk, list) else bk.get("rows", [])
print("备份条数:", len(recs), "示例键:", list(recs[0].keys()) if recs else "-")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
bad = 0
for r in recs:
    qid = r.get("id") or r.get("qid")
    cur = c.execute("SELECT answer, has_answer FROM questions WHERE id=?", (qid,)).fetchone()
    new = r.get("answer") or ""
    if not cur or (cur["answer"] or "") != new or not cur["has_answer"]:
        bad += 1
        if bad <= 5:
            print("不一致", qid, "库:", (cur["answer"] if cur else None), "备份new:", new)
print("不一致条数:", bad)
print("带答案题:", c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1").fetchone()[0])
print("无答案题:", c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=0").fetchone()[0])
