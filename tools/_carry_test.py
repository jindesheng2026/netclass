# -*- coding: utf-8 -*-
"""验证 D202 答案保留：6192（学生版，20 题 14 答案）force 重解析后答案不丢。"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
import ingest

RID = 6192
r0 = db.q1("SELECT name,parse_status,question_count,answer_count,parse_msg FROM resources WHERE id=?", (RID,))
qs0 = db.qall("SELECT seq,qtype,stem,answer,analysis,has_answer FROM questions WHERE resource_id=? ORDER BY seq", (RID,))
bak = os.path.join(ROOT, "data", "backup", "卷%d_重解析前_%s.json" % (RID, time.strftime("%Y%m%d_%H%M%S")))
with open(bak, "w", encoding="utf-8") as f:
    json.dump({"resource": dict(r0), "questions": [dict(x) for x in qs0]}, f, ensure_ascii=False, indent=1)
print("重解析前：%d 题 / %d 答案 | %s" % (r0["question_count"], r0["answer_count"], (r0["name"] or "")[:40]))
print("备份 ->", bak)

res = ingest.parse_one(RID, force=True)
print("\nparse_one 返回：", {k: res.get(k) for k in ("ok", "status", "count", "answer_count", "msg")})

r1 = db.q1("SELECT parse_status,question_count,answer_count,parse_msg FROM resources WHERE id=?", (RID,))
print("\n重解析后：%d 题 / %d 答案 / %s" % (r1["question_count"], r1["answer_count"], r1["parse_status"]))
print("parse_msg：", r1["parse_msg"])

qs1 = db.qall("SELECT seq,has_answer,substr(stem,1,42) s,substr(answer,1,18) a FROM questions WHERE resource_id=? ORDER BY seq", (RID,))
print("\n逐题：")
for q in qs1:
    print("  %2s ans=%s %-44s %s" % (q["seq"], q["has_answer"], q["s"], q["a"] or ""))
