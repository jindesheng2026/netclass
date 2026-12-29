# -*- coding: utf-8 -*-
import sqlite3, os
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")

for t, label in (("_p07_bak","D449 选项残文"), ("_o26_bak","D448 填空答案位"), ("_q05_bak","D450 误挂图")):
    ids = [r[0] for r in c.execute(f"SELECT DISTINCT id FROM {t}").fetchall()]
    ph = ",".join("?"*len(ids))
    n, pick, final, bad, cond, txt, ans = c.execute(
        f"""SELECT COUNT(*),SUM(pickable=1),SUM(is_final=1),SUM(COALESCE(opts_bad,0)=1),
           SUM(COALESCE(cond_bad,0)=1),SUM(COALESCE(txt_bad,0)=1),SUM(has_answer=1)
           FROM questions WHERE id IN ({ph})""", ids).fetchone()
    print(f"{label} {t}: {n} 题 | pickable={pick} final={final} opts_bad={bad} cond_bad={cond} txt_bad={txt} 有答案={ans}")
    # 既 pickable=1 又 opts_bad=0 且 final=1 的（真正进组卷池）
    inpool = c.execute(
        f"SELECT COUNT(*) FROM questions WHERE id IN ({ph}) AND pickable=1 AND COALESCE(opts_bad,0)=0 AND is_final=1", ids).fetchone()[0]
    print(f"   真正进组卷池(pickable=1+opts_bad=0+final=1): {inpool}")

# 直查本题各入口 SQL
print("\n#2184979 直查:", c.execute("SELECT COUNT(*) FROM questions WHERE id=2184979").fetchone()[0])
c.close()
