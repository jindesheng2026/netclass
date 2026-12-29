# -*- coding: utf-8 -*-
"""页眉清理写库后复核：按备份逐条比对"""
import os, json, sqlite3, glob
os.chdir(r"E:\jin\netclass")
p = sorted(glob.glob(r"data\backup\页眉清理_*.json"))[-1]
bk = json.load(open(p, encoding="utf-8"))
print("备份", os.path.basename(p), len(bk))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
bad = 0
for r in bk:
    cur = c.execute("SELECT %s AS v FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()
    if not cur or (cur["v"] or "").strip() != (r["new"] or "").strip():
        bad += 1
        if bad <= 3:
            print("不一致", r["qid"], r["field"])
print("不一致:", bad, "/", len(bk))
# 全库再扫一遍残留
import re
H_PAGE = re.compile(r"^(页|第\s*\d+\s*页(\s*共\s*\d+\s*页)?|共\s*\d+\s*页)$")
n = 0
for r in c.execute("SELECT id, stem, answer FROM questions"):
    for f in ("stem", "answer"):
        for ln in (r[f] or "").split("\n"):
            if H_PAGE.match(ln.strip()):
                n += 1
                break
print("仍含整行页脚标记的题:", n)
