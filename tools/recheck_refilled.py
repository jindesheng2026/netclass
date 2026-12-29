# -*- coding: utf-8 -*-
"""本轮补回答案的 652 题：cond_bad 是当年「答案误抓题干」同批打的，答案补好后要复检。
只保留两条硬伤才继续压制：公式碎片（（ ）后跟数字）、如图但没图。其余放回可选题池。
用法: python tools/recheck_refilled.py [--apply]
"""
import sqlite3, csv, re, os, sys, collections
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); os.chdir(ROOT)
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
RE_FRAG = re.compile(r"（\s*）\s*\n?\s*[－\-−]?\d|\(\s*\)\s*\n\s*\d")

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
qids = []
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row and row[1].startswith("回原卷补答案"):
            qids.append(int(row[0]))
qids = sorted(set(qids))
ph = ",".join("?" * len(qids))
rows = c.execute("select id, qtype, stem, answer, images, cond_bad, opts_bad from questions where id in (%s)" % ph, qids).fetchall()
print("补答案题 %d，其中 cond_bad=1 %d" % (len(rows), sum(1 for r in rows if r["cond_bad"])))

keep, free = [], []
for r in rows:
    s = r["stem"] or ""
    hard = []
    if RE_FRAG.search(s):
        hard.append("公式碎片")
    if "如图" in s and not (r["images"] or "").strip(" []"):
        hard.append("如图缺图")
    if r["opts_bad"]:
        hard.append("选项坏")
    if hard:
        keep.append((r, "+".join(hard)))
    elif r["cond_bad"]:
        free.append(r)
print("复检后仍压制 %d %s；解禁 %d" % (len(keep), collections.Counter(k[1] for k in keep).most_common(), len(free)))
for r in free[:6]:
    print("  解禁 #%s %s | %s" % (r["id"], r["qtype"], (r["stem"] or "")[:60].replace("\n", "⏎")))

if not APPLY:
    print("[dry-run] 加 --apply")
    raise SystemExit
if free:
    ids = [r["id"] for r in free]
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        c.execute("update questions set cond_bad=0 where id in (%s)" % ",".join("?" * len(chunk)), chunk)
    c.commit()
print("已解禁 %d 条" % len(free))
