# -*- coding: utf-8 -*-
import sqlite3, os, ast, csv, re
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

# 大盘
print("总:", con.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
print("在池:", con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("池外:", con.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0])

# D516 flag 计数
for row in con.execute("SELECT flag,sev,COUNT(*) n FROM quality_flags WHERE source='d516' GROUP BY flag,sev"):
    print("flag:", row["flag"], "sev", row["sev"], "n", row["n"])

# 抽检备份表对照：102 条里抽 8 条，比对旧/新题干
bak = con.execute("SELECT id,stem,answer,ts FROM _d513_bak WHERE ts=(SELECT MAX(ts) FROM _d513_bak)").fetchall()
print("\n备份条数(本轮):", len(bak))
import random
random.seed(7)
for b in random.sample(bak, min(8, len(bak))):
    cur = con.execute("SELECT stem,answer FROM questions WHERE id=?", (b["id"],)).fetchone()
    print("="*66)
    print("#", b["id"])
    print("  旧题干:", (b["stem"] or "")[:60])
    print("  新题干:", (cur["stem"] or "")[:60])
    print("  答案  :", (cur["answer"] or "")[:24])
con.close()
