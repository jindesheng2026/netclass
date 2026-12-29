# -*- coding: utf-8 -*-
import sqlite3, csv, collections, sys, re
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf, parser
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
rids = sorted(set(int(r["卷id"]) for r in rows))
pdfr = []
for rid in rids:
    e, p, n, qc = c.execute("select ext, path, name, question_count from resources where id=?", (rid,)).fetchone()
    if e == ".pdf": pdfr.append((rid, p, n, qc))
print("候选 PDF 卷", len(pdfr))
for rid, p, n, qc in pdfr:
    try:
        b = parser._pdf_blocks(pymupdf.open(p))
    except Exception as e:
        print("  rid%-6s 打开失败 %s" % (rid, e)); continue
    print("  rid%-6s 库内题%-3s PDF块%-3s %s" % (rid, qc, len(b), (n or "")[:34]))
