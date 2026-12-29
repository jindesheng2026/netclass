# -*- coding: utf-8 -*-
"""撤销误标 notpaper：从备份 json 恢复题与状态。
用法: python tools/_under_unmark.py --json data/backup/xxx.json --rids 2286,17634,17744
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
for b in bak:
    if b["rid"] not in rids:
        continue
    qs = b["questions"]
    n_ans = sum(1 for q in qs if q.get("has_answer"))
    with conn:
        conn.execute("DELETE FROM questions WHERE resource_id=?", (b["rid"],))
        for q in qs:
            vals = [q.get(c) for c in COLS]
            conn.execute("INSERT INTO questions(%s) VALUES(%s)" % (",".join(COLS), ",".join("?" * len(COLS))), vals)
        conn.execute("UPDATE resources SET parse_status=?, question_count=?, answer_count=?, parse_msg=? WHERE id=?",
                     ("parsed" if n_ans else "noanswer", len(qs), n_ans,
                      "恢复：欠切扫描判为答案文件，经复核属图片版试卷/抽取失败，撤销非试卷标记", b["rid"]))
    print("恢复卷", b["rid"], (b["name"] or "")[:40], "题", len(qs), "答", n_ans)
print("notpaper 现状:", conn.execute("SELECT COUNT(*) FROM resources WHERE parse_status='notpaper'").fetchone()[0])
