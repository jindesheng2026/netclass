# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0, r"E:\jin\netclass")
import db
QNO = re.compile(r"\n?\s*(\d{1,4})[．.、]\s*(（\d{4}|【)[^）】]{0,40}[）】]")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id, stem, options, answer from questions where stem like '%要点诠释%' and pickable=1").fetchall()
print("池内 25 条分类：")
A = []
B = []
for r in rows:
    t = tuple(r)
    stem = t[1] or ""
    m = QNO.search(stem)
    opts = t[2] or "[]"
    has_opt = opts not in ("[]", "", None)
    if m:
        A.append((t[0], m.start(), m.group(0)[:30], has_opt, len(stem)))
    else:
        B.append((t[0], has_opt, len(stem)))
print("\n=== A 类：知识点 + 题号 + 真题干（可剥）===")
for x in A:
    print("#%-8s pos=%-4s opt=%-3s len=%-4s 锚=%r" % (x[0], x[1], "Y" if x[3] else "N", x[4], x[2]))
print("A 合计:", len(A))
print("\n=== B 类：纯知识点（出池）===")
for x in B:
    print("#%-8s opt=%-3s len=%-4s" % (x[0], "Y" if x[1] else "N", x[2]))
print("B 合计:", len(B))
