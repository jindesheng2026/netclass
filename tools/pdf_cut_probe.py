# -*- coding: utf-8 -*-
"""PDF 公式区裁图探针：python tools\pdf_cut_probe.py <rid> <seq>"""
import sys, os, re
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf
import parser as P

MATH = re.compile(r'SymbolMT|CambriaMath|Cambria Math|MTExtra|MT Extra|Symbol|Euclid', re.I)
OUT = r"E:\jin\netclass\data\export"

def is_math(s):
    if MATH.search(s["font"]): return True
    return any(0xF000 <= ord(ch) <= 0xF0FF for ch in s["text"])

def block_spans(pg, rect):
    out = []
    for b in pg.get_text("dict", clip=rect)["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                if s["text"].strip():
                    out.append(s)
    return out

def cluster_rows(spans):
    rows = []
    for s in spans:
        y0, y1 = s["bbox"][1], s["bbox"][3]
        yc, h = (y0 + y1) / 2.0, y1 - y0
        for r in rows:
            if abs(r["yc"] - yc) < max(h, r["h"]) * 0.55:
                r["spans"].append(s); r["h"] = max(r["h"], h); break
        else:
            rows.append({"yc": yc, "h": h, "spans": [s]})
    for r in rows: r["spans"].sort(key=lambda s: s["bbox"][0])
    rows.sort(key=lambda r: r["yc"])
    return rows

def formula_runs(row):
    """行内连续 math span 合并"""
    runs, cur = [], []
    for s in row["spans"]:
        if is_math(s):
            if cur and s["bbox"][0] - cur[-1]["bbox"][2] > 26:
                runs.append(cur); cur = []
            cur.append(s)
        else:
            if cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    return runs

def main(rid, seq):
    import sqlite3
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
    path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
    doc = pymupdf.open(path)
    blocks = P._pdf_blocks(doc)
    b = blocks.get(seq)
    print("题块:", b and {k: round(v, 1) if isinstance(v, float) else v for k, v in b.items() if k != 'text'})
    if not b: return
    pg = doc[b["pno"]]
    rect = pymupdf.Rect(b["x0"], b["y0"] - 2, b["x1"], b["y1"])
    spans = block_spans(pg, rect)
    rows = cluster_rows(spans)
    print(f"\n共 {len(rows)} 行，逐行输出：")
    for k, r in enumerate(rows):
        runs = formula_runs(r)
        print(f"\n[行{k}] y={r['yc']:.0f}")
        for s in r["spans"]:
            mark = "M" if is_math(s) else " "
            print(f"   {mark} [{s['font'][:22]:22s}] {s['text'][:30]!r} x={s['bbox'][0]:.0f}")
        print(f"   → 公式段 {len(runs)} 个")
        for ri, run in enumerate(runs):
            x0 = min(s["bbox"][0] for s in run); x1 = max(s["bbox"][2] for s in run)
            y0 = min(s["bbox"][1] for s in run) - 1.5; y1 = max(s["bbox"][3] for s in run) + 1.5
            rr = pymupdf.Rect(x0, y0, x1, y1)
            fn = os.path.join(OUT, f"_cut_{rid}_{seq}_r{k}_{ri}.png")
            pg.get_pixmap(clip=rr, dpi=300).save(fn)
            print(f"     cut r{k}_{ri} {rr.width:.0f}x{rr.height:.0f} -> {os.path.basename(fn)}")

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
