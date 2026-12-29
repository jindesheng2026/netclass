# -*- coding: utf-8 -*-
"""探针：把行分组从「cy 容差 4.2」改为「按字底 y1 聚行」，看分式分子/分母能否分开"""
import sys, statistics
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import pymupdf
from _pdf_sym_rebuild import fix

def raw_chars(pg):
    raw = pg.get_text("rawdict")
    chars = []
    for blk in raw["blocks"]:
        if blk.get("type") != 0:
            continue
        for ln in blk.get("lines", []):
            for sp in ln["spans"]:
                for ch in sp["chars"]:
                    c = ch["c"]
                    if c.strip() == "" and ord(c) < 127:
                        continue
                    bb = ch["bbox"]
                    chars.append(dict(c=fix(c), x0=bb[0], x1=bb[2], y0=bb[1], y1=bb[3],
                                      cy=(bb[1] + bb[3]) / 2, size=sp["size"]))
    return chars

pdf = r"E:\jin\netclass\data\media\review\src\737982.pdf"
import os
if not os.path.exists(pdf):
    import review_kit as RK
    pdf = RK.to_pdf(737982)
doc = pymupdf.open(pdf)
pg = doc[1]
chars = raw_chars(pg)
base = statistics.median([c["size"] for c in chars])
big = [c for c in chars if c["size"] >= base * 0.88]
small = [c for c in chars if c["size"] < base * 0.88]
big.sort(key=lambda z: (z["y1"], z["x0"]))
groups = []
for ch in big:
    if groups and abs(ch["y1"] - groups[-1]["y1"]) <= 3.5:
        groups[-1]["chars"].append(ch)
        groups[-1]["y1"] = max(groups[-1]["y1"], ch["y1"])
        groups[-1]["y0"] = min(groups[-1]["y0"], ch["y0"])
    else:
        groups.append(dict(y1=ch["y1"], y0=ch["y0"], chars=[ch]))
for ch in small:
    if not groups:
        groups.append(dict(y1=ch["y1"], y0=ch["y0"], chars=[ch])); continue
    g = min(groups, key=lambda x: abs((x["y0"] + x["y1"]) / 2 - ch["cy"]))
    if abs((g["y0"] + g["y1"]) / 2 - ch["cy"]) <= 10:
        g["chars"].append(ch)
        g["y0"] = min(g["y0"], ch["y0"]); g["y1"] = max(g["y1"], ch["y1"])
    else:
        groups.append(dict(y1=ch["y1"], y0=ch["y0"], chars=[ch]))
groups.sort(key=lambda g: (g["y1"], min(c["x0"] for c in g["chars"])))
print('组数', len(groups))
for g in groups:
    g["chars"].sort(key=lambda z: z["x0"])
    s = ''.join(c["c"] for c in g["chars"])
    if 280 <= g["y1"] <= 340 or 250 <= g["y1"] <= 280:
        print('y0=%6.1f y1=%6.1f x=%6.1f..%6.1f | %s' % (
            g["y0"], g["y1"], min(c["x0"] for c in g["chars"]), max(c["x1"] for c in g["chars"]), s))
doc.close()
