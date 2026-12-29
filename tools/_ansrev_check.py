# -*- coding: utf-8 -*-
"""核对一对答案卷→试卷的逐题命中：打印试卷题干片段 + 匹配到的答案"""
import os, sys
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, parser, answer_carry

ans, std = int(sys.argv[1]), int(sys.argv[2])
nshow = int(sys.argv[3]) if len(sys.argv) > 3 else 6
rec = dict(db.q1("SELECT * FROM resources WHERE id=?", (ans,)))
status, qs, msg, q = parser.parse_resource(rec)
idx = answer_carry.index(qs)
full, head = idx
rows = db.qall("SELECT id,seq,stem,answer FROM questions WHERE resource_id=? "
               "AND trim(coalesce(answer,''))='' ORDER BY seq", (std,))
out = ["答案卷 %d %s | 解析 %d 题 有答 %d | 索引 %d" % (ans, (rec["name"] or "")[:44], len(qs),
           sum(1 for x in qs if x.get("answer")), len(full)), "试卷 %d 无答案 %d 题" % (std, len(rows)), ""]
n = 0
for r in rows:
    k = answer_carry.key(r["stem"])
    v = full.get(k) if k else None
    tag = "HIT " if v else "miss"
    out.append("[%s] #%s seq%s %s" % (tag, r["id"], r["seq"], (r["stem"] or "").replace("\n", " ")[:90]))
    if v:
        out.append("       答: %s" % (v[0] or "").replace("\n", " ")[:120])
        n += 1
    if n >= nshow and nshow:
        break
out.append("\n命中 %d / %d" % (sum(1 for r in rows if answer_carry.key(r["stem"]) in full), len(rows)))
open(r"data\_rev_check.txt", "w", encoding="utf-8").write("\n".join(out))
