# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cur = c.cursor()
NL = chr(10)
# 1) 空顿号行（「、」落单）
n1 = cur.execute("select count(*) from questions where pickable=1 and stem like ?", ("%" + NL + "、" + NL + "%",)).fetchone()[0]
# 2) 单大写字母独占一行
pat = "%" + NL + "%"
n2 = 0
for L in "ABCDEFGH":
    n2 += cur.execute("select count(*) from questions where pickable=1 and (stem like ? or stem like ? or stem like ?)",
                      (NL + L + NL + "%", "%" + NL + L + NL + "%", "%" + NL + L + NL,)).fetchone()[0]
# 3) 两者同时出现（本例特征）
rows = cur.execute("select id,resource_id,substr(stem,1,120) from questions where pickable=1 and stem like ?", ("%" + NL + "、" + NL + "%",)).fetchall()
both = []
for qid, rid, s in rows:
    if re.search(r"\n[A-H]\s*\n", s or "") or re.search(r"\n[A-H]\s*$", s or ""):
        both.append((qid, rid))
print("池内含「独立顿号行」的题:", n1)
print("池内含「单个大写字母独占一行」的题:", n2)
print("两者同时出现:", len(both))
for b in both[:15]: print("  ", b)
