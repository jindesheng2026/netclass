# -*- coding: utf-8 -*-
"""PDF 公式区裁图探针 v2
  python tools\pdf_cut.py probe <rid> <seq>
"""
import sys, os, re, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf
import parser as P

OUT = r"E:\jin\netclass\data\export"
MATH = re.compile(r'SymbolMT|CambriaMath|Cambria Math|MTExtra|MT Extra|Symbol|Euclid|MathType', re.I)

def is_math(s):
    if MATH.search(s["font"]):
        return True
    return any(0xF020 <= ord(ch) <= 0xF0FF for ch in s["text"])

def spans_in(pg, rect):
    out = []
    for b in pg.get_text("dict", clip=rect)["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                if s["text"].strip():
                    out.append(s)
    return out

def qrect(blocks, seq, page_h):
    b = blocks.get(seq)
    if not b:
        return None
    pno = b["pno"]
    y0 = b["y0"] - 34
    same = [v for k, v in blocks.items() if v["pno"] == pno]
    above = [v["y1"] for v in same if v["y1"] < b["y0"] - 1]
    below = [v["y0"] for v in same if v["y0"] > b["y0"] + 1]
    if above: y0 = max(min(above) + 1, b["y0"] - 34)
    y1 = b["y1"] + 2
    if below: y1 = min(y1, min(below) - 1)
    y1 = min(y1, page_h - 8)
    return pymupdf.Rect(max(6, b["x0"] - 8), max(6, y0), b["x1"] + 8, y1), pno

def bands(spans, gap=22):
    """公式 span 按 y 聚成带"""
    if not spans: return []
    ss = sorted(spans, key=lambda s: s["bbox"][1])
    out = [[ss[0]]]
    for s in ss[1:]:
        if s["bbox"][1] - max(x["bbox"][3] for x in out[-1]) > gap:
            out.append([s])
        else:
            out[-1].append(s)
    return out

def main(rid, seq):
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
    path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
    doc = pymupdf.open(path)
    blocks = P._pdf_blocks(doc)
    r = qrect(blocks, seq, doc[blocks[seq]["pno"]].rect.height)
    if not r:
        print("找不到题块"); return
    rect, pno = r
    pg = doc[pno]
    sp = spans_in(pg, rect)
    math = [s for s in sp if is_math(s)]
    print(f"题块 {rect.width:.0f}x{rect.height:.0f} p{pno+1} span{len(sp)} math{len(math)}")
    if len(math) < 3:
        print("→ B 类：数学 span 太少，不适用公式裁图"); return
    bs = bands(math)
    print(f"→ {len(bs)} 个公式带")
    pre, post = [], []
    for i, bd in enumerate(bs):
        x0 = min(s["bbox"][0] for s in bd) - 2; x1 = max(s["bbox"][2] for s in bd) + 2
        y0 = min(s["bbox"][1] for s in bd) - 2; y1 = max(s["bbox"][3] for s in bd) + 2
        fr = pymupdf.Rect(x0, y0, x1, y1)
        fn = os.path.join(OUT, f"_cutp_{rid}_{seq}_{i}.png")
        pg.get_pixmap(clip=fr, dpi=300).save(fn)
        print(f"   带{i} {fr.width:.0f}x{fr.height:.0f} -> {os.path.basename(fn)}")
    fx0 = min(s["bbox"][0] for s in math) - 2
    fx1 = max(s["bbox"][2] for s in math) + 2
    for s in sp:
        if is_math(s): continue
        cx = (s["bbox"][0] + s["bbox"][2]) / 2
        if cx < fx0: pre.append(s)
        elif cx > fx1: post.append(s)
    def join(ss):
        ss = sorted(ss, key=lambda s: (round(s["bbox"][1]), s["bbox"][0]))
        return "".join(s["text"] for s in ss).strip()
    print("\n重建:", join(pre), "【IMG】", join(post))

if __name__ == "__main__":
    main(int(sys.argv[2]), int(sys.argv[3]))
