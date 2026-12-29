# -*- coding: utf-8 -*-
"""探测：`¹` `£` 在不同卷里分别属于哪个字体，区分「化学上标 ⁻¹」与「SymbolMT ≠」"""
import os, sys, random, sqlite3, collections, re
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rids = [r["resource_id"] for r in c.execute("""SELECT DISTINCT q.resource_id FROM questions q
        WHERE (q.stem LIKE '%¹%' OR q.stem LIKE '%£%' OR q.answer LIKE '%¹%' OR q.answer LIKE '%£%')
        AND q.resource_id IN (SELECT id FROM resources)""")]
print("涉及卷", len(rids))
random.seed(3)
pick = random.sample(rids, min(40, len(rids)))
stat = collections.Counter()
for rid in pick:
    res = c.execute("SELECT path, subject FROM resources WHERE id=?", (rid,)).fetchone()
    if not res or not os.path.exists(res["path"]):
        stat["缺PDF"] += 1; continue
    subj = res["subject"]
    try:
        doc = fitz.open(res["path"])
    except Exception:
        stat["打不开"] += 1; continue
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            if b["type"] != 0: continue
            for l in b["lines"]:
                for s in l["spans"]:
                    for ch in ("¹", "£", "¥"):
                        if ch in s["text"]:
                            is_sym = s["font"].startswith("Symbol")
                            stat["%s|%s|%s" % (ch, subj, "Symbol" if is_sym else s["font"][:14])] += 1
    doc.close()
for k, v in stat.most_common(30):
    print("  %-28s %d" % (k, v))
