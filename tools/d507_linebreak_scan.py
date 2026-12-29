# -*- coding: utf-8 -*-
"""d507 题干逐字换行塌陷全库扫描（只读 dry）。
短行：去空格/标点/IMG 后长度 <=2（单字/单字母变量独占行）。
统计短行占比分布、1885929 同类候选与样例。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(u"[\s．。；;：:、，,？?！!（）()＿_＿\-—＝=·]")

def line_len(s):
    s = IMG.sub("", s)
    return len(PUNCT.sub("", s))

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
buck = collections.Counter()
cand = []
dist = collections.Counter()
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions"):
    stem = r["stem"] or ""
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 4:
        n += 1; continue
    sl = [line_len(x) for x in lines]
    short = sum(1 for x in sl if x <= 2)
    total = sum(sl)
    ratio = short / len(lines)
    dist[round(ratio, 1)] += 1
    if total >= 15 and ratio >= 0.4 and short >= 3:
        buck["候选"] += 1
        if len(cand) < 40:
            cand.append((r["id"], r["qtype"], len(lines), short, round(ratio, 2), stem[:70].replace("\n", " / ")))
    n += 1

print("扫描", n, "| 候选(短行占比≥0.4 且≥3 短行, 总字≥15)", buck["候选"])
print("--- 短行占比分布 ---")
for k, v in sorted(dist.items()): print(f"  {k:.1f} {v}")
print("--- 候选样例 ---")
for x in cand[:30]: print("  ", x[0], x[1], "行", x[2], "短", x[3], "比", x[4], "|", x[5])

# 1885929 自身指标
d = con.execute("SELECT stem FROM questions WHERE id=?", (1885929,)).fetchone()
if d:
    lines = [x for x in d["stem"].split("\n") if x.strip()]
    sl = [line_len(x) for x in lines]
    print("1885929 行", len(lines), "短行", sum(1 for x in sl if x<=2),
          "占比", round(sum(1 for x in sl if x<=2)/len(lines), 2), "总字", sum(sl))
con.close()
