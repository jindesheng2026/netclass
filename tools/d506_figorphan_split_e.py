# -*- coding: utf-8 -*-
"""细化 E 双空类：E0 纯文字(不含图字) 误挂清标候选；E1 含图字 潜在缺图留档。只读 dry。"""
import sqlite3, re, os, csv, collections, json

DB = r"E:\jin\netclass\data\app.db"
IMG_RE = re.compile(r"【IMG:([^】]+)】")
PAT = re.compile(r"如图|见图|上图|下图|图①|图②|图1|图2|图中|右图|左图|图线|图）")
OUT = r"E:\jin\netclass\data\export"

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
rows = list(csv.reader(open(os.path.join(OUT, "d506_figorphan_E.csv"), encoding="utf-8-sig")))[1:]
qids = [r[0] for r in rows]
e0, e1 = [], []
for i in range(0, len(qids), 900):
    b = qids[i:i+900]; ph = ",".join("?"*len(b))
    for r in con.execute(f"SELECT id,resource_id,stem,options,analysis,answer FROM questions WHERE id IN ({ph})", b):
        qid, rid, st, op, an, ans = r
        txt = (st or "") + (op or "") + (an or "")
        if PAT.search(txt):
            e1.append((qid, rid, 1 if not (ans or "").strip() else 0))
        else:
            e0.append((qid, rid, 1 if not (ans or "").strip() else 0))
print("E0 纯文字误挂:", len(e0), "| 其中缺答案", sum(x[2] for x in e0))
print("E1 含图字潜在缺图:", len(e1), "| 其中缺答案", sum(x[2] for x in e1))
for tag, data in (("E0", e0), ("E1", e1)):
    with open(os.path.join(OUT, f"d506_figorphan_{tag}.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["qid", "rid", "ans_empty"]); w.writerows(data)
con.close()
