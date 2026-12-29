# -*- coding: utf-8 -*-
import csv, sqlite3, re, sys, collections
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf, parser
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
pdf = [(r, c.execute("select path from resources where id=?", (int(r["卷id"]),)).fetchone()[0]) for r in rows
       if c.execute("select ext from resources where id=?", (int(r["卷id"]),)).fetchone()[0] == ".pdf"]
print("PDF 对", len(pdf))
norm = lambda s: re.sub(r"\s+", "", s or "")
bypath = collections.defaultdict(list)
for r, p in pdf: bypath[p].append(r)
res = collections.Counter(); detail = []
for path, pairs in bypath.items():
    try:
        doc = pymupdf.open(path)
        blocks = parser._pdf_blocks(doc)
    except Exception as e:
        print("open fail", path[:60], e); continue
    for r in pairs:
        a_seq, b_seq = int(r["前seq"]), int(r["后seq"])
        bt = blocks.get(b_seq, {}).get("text")
        at = blocks.get(a_seq, {}).get("text")
        a_stem = c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()[0] or ""
        if not bt:
            res["PDF无B块"] += 1; detail.append((r["卷id"], a_seq, "PDF无B块", "")); continue
        key = norm(bt)[:20]
        in_stem = key and key in norm(a_stem)
        in_ablock = key and at and key in norm(at)
        if in_ablock:
            res["PDF块本身已含B（版面切分错）"] += 1
            detail.append((r["卷id"], a_seq, "PDF块含B", norm(at)[:60]))
        elif in_stem:
            res["库A吞了B（解析错）"] += 1
            detail.append((r["卷id"], a_seq, "库A吞B", norm(a_stem)[-60:]))
        else:
            res["两边都不含（纯文本误报）"] += 1
print(dict(res))
for d in detail[:12]: print("  ", d)
