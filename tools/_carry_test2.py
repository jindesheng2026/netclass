# -*- coding: utf-8 -*-
"""从备份恢复 6192 到「20 题 14 答案」，再走一遍真实重解析，验证 D202 保护。"""
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
import ingest

RID = 6192
bak = sorted(glob.glob(os.path.join(ROOT, "data", "backup", "卷6192_重解析前_*.json")))[-1]
data = json.load(open(bak, encoding="utf-8"))
qs = data["questions"]
print("从备份恢复：%s（%d 题）" % (os.path.basename(bak), len(qs)))

FIELDS = ("resource_id", "seq", "src_seq", "qtype", "stem", "options", "answer", "analysis",
          "points", "score", "difficulty", "images", "has_answer", "opts_bad", "cond_bad",
          "cond_reason", "pickable", "kp", "txt_bad", "txt_reason", "sub",
          "diff_score", "diff_star", "is_final")
with db.db() as conn:
    conn.execute("DELETE FROM questions WHERE resource_id=?", (RID,))
    for q in qs:
        cols = [f for f in FIELDS if f in q and f != "resource_id"]
        conn.execute("INSERT INTO questions(resource_id,%s) VALUES(?,%s)"
                     % (",".join(cols), ",".join("?" * len(cols))),
                     [RID] + [q.get(f) for f in cols])
    na = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (RID,)).fetchone()[0]
    conn.execute("UPDATE resources SET parse_status='parsed', question_count=?, answer_count=? WHERE id=?",
                 (len(qs), na, RID))
print("恢复后：%d 题 / %d 答案" % (len(qs), na))

res = ingest.parse_one(RID, force=True)
print("\n重解析返回：", {k: res.get(k) for k in ("ok", "status", "count", "answer_count", "msg")})
r = db.q1("SELECT parse_status,question_count,answer_count,parse_msg FROM resources WHERE id=?", (RID,))
print("重解析后：%d 题 / %d 答案 / %s" % (r["question_count"], r["answer_count"], r["parse_status"]))
print("parse_msg：", r["parse_msg"])
