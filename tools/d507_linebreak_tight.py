# -*- coding: utf-8 -*-
"""收紧：单字母独立行（整行去标点后 1 个字母/希腊字母）计数与样例。只读 dry。"""
import sqlite3, sys, os, re, collections
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(u"[\s．。；;：:、，,？?！!（）()＿_＿\-—＝=·★☆□○△◇]")
LET = re.compile(u"^[a-zA-Zαβγδεζηθικλμνξοπρστυφχψω]$")

def clean(s):
    return PUNCT.sub("", IMG.sub("", s))

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
cand = []
dist = collections.Counter()
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions"):
    stem = r["stem"] or ""
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 3: n += 1; continue
    single = [clean(x) for x in lines if LET.match(clean(x))]
    ratio = len(single)/len(lines)
    dist[len(single)] += 1
    if len(single) >= 2:
        cand.append((r["id"], r["qtype"], len(lines), len(single), round(ratio,2),
                     stem[:72].replace("\n", " / ")))
    n += 1

print("扫描", n, "| 单字母独立行≥2 题数", len(cand))
print("--- 单字母行条数分布 ---")
for k, v in sorted(dist.items()):
    if k >= 1: print(f"  {k} 行 {v}")
print("--- 样例(前30) ---")
for x in cand[:30]: print("  ", x[0], x[1], "行", x[2], "单字母", x[3], "|", x[5])

d = con.execute("SELECT stem FROM questions WHERE id=?", (1885929,)).fetchone()
if d:
    lines = [clean(x) for x in d["stem"].split("\n") if x.strip()]
    print("1885929 单字母行", sum(1 for x in lines if LET.match(x)))
con.close()
