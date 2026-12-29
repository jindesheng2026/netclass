# -*- coding: utf-8 -*-
"""从欠切重解备份恢复指定卷的旧题（用于重解后 0 题/缩水的卷）。
用法: python tools/_under_restore.py --json data/backup/xxx.json --rids 57212,57211
"""
import os, sys, json, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
p = sys.argv[sys.argv.index("--json") + 1]
rids = set(int(x) for x in sys.argv[sys.argv.index("--rids") + 1].split(","))
bak = json.load(open(p, encoding="utf-8"))
conn = sqlite3.connect(r"data/app.db", timeout=60)
conn.execute("PRAGMA journal_mode=WAL")
conn.row_factory = sqlite3.Row
COLS = ["id", "resource_id", "seq", "src_seq", "qtype", "stem", "options", "answer", "analysis", "points",
        "score", "difficulty", "images", "has_answer", "opts_bad", "cond_bad", "cond_reason", "pickable",
        "kp", "txt_bad", "txt_reason", "sub", "diff_score", "diff_star", "is_final"]
done = 0
for b in bak:
    if b["rid"] not in rids:
        continue
    qs = b["old_questions"]
    n_ans = sum(1 for q in qs if q.get("has_answer"))
    with conn:
        conn.execute("DELETE FROM questions WHERE resource_id=?", (b["rid"],))
        conn.execute("DELETE FROM question_fp WHERE qid IN (SELECT id FROM questions WHERE resource_id=?)", (b["rid"],))
        for q in qs:
            if not q.get("seq"):
                continue
            use = [c for c in COLS if c == "resource_id" or q.get(c) is not None]
            vals = [b["rid"] if c == "resource_id" else q.get(c) for c in use]
            conn.execute("INSERT INTO questions(%s) VALUES(%s)" % (",".join(use), ",".join("?" * len(use))), vals)
        conn.execute("UPDATE resources SET parse_status=?, question_count=?, answer_count=?, parse_msg=? WHERE id=?",
                     ("parsed" if n_ans else "noanswer", len(qs), n_ans,
                      "重解失败（卷面抽不出题）已回滚为原题：%d 题 %d 答案" % (len(qs), n_ans), b["rid"]))
    print("恢复卷", b["rid"], (b.get("name") or "")[:44], "题", len(qs), "答", n_ans)
    done += 1
print("共恢复", done, "卷")
