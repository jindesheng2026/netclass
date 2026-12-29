# -*- coding: utf-8 -*-
import sys, os, re, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf
import parser as P
import importlib.util
spec = importlib.util.spec_from_file_location("pc", r"E:\jin\netclass\tools\pdf_cut.py")
pc = importlib.util.module_from_spec(spec); spec.loader.exec_module(pc)

BR = re.compile(r'(?m)^\s*[ìíîï]\s*$')
OP = re.compile(r'[×÷]\s*[-−]\s*(?:[+＋]|[)）]|$)')
SYM = re.compile(r'[£Å´]')
def broken(s):
    s = s or ''
    return bool(BR.search(s) or OP.search(s) or SYM.search(s))

rid = int(sys.argv[1])
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
qs = c.execute("select id,seq,stem,qtype from questions where resource_id=? order by seq", (rid,)).fetchall()
doc = pymupdf.open(path)
blocks = P._pdf_blocks(doc)
print(f"卷{rid} 题{len(qs)} 题块{len(blocks)} 页{doc.page_count}")
okA = okB = 0; bad = []
for qid, seq, stem, ty in qs:
    if not broken(stem):
        continue
    r = pc.qrect(blocks, seq, doc[blocks[seq]["pno"]].rect.height) if seq in blocks else None
    if not r:
        bad.append((seq, "无题块")); continue
    rect, pno = r
    sp = pc.spans_in(doc[pno], rect)
    math = [s for s in sp if pc.is_math(s)]
    if len(math) < 3:
        okB += 1; bad.append((seq, f"B类 math{len(math)}")); continue
    bs = pc.bands(math)
    bs = [b for b in bs if len(b) >= 2]
    if not bs:
        okB += 1; bad.append((seq, "带过滤后为空")); continue
    okA += 1
    pre = []; post = []
    fx0 = min(s["bbox"][0] for s in math) - 2; fx1 = max(s["bbox"][2] for s in math) + 2
    for s in sp:
        if pc.is_math(s): continue
        cx = (s["bbox"][0] + s["bbox"][2]) / 2
        if cx < fx0: pre.append(s)
        elif cx > fx1: post.append(s)
    j = lambda ss: "".join(x["text"] for x in sorted(ss, key=lambda z: (round(z["bbox"][1]), z["bbox"][0]))).strip()
    print(f"  seq{seq} A类 {len(bs)}带 | {j(pre)[:40]} 【IMG】 {j(post)[:40]}")
print(f"\n塌陷题: A类可修 {okA}，B类/失败 {okB}")
for x in bad[:10]: print("   无法修:", x)
