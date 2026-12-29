# -*- coding: utf-8 -*-
"""PDF 塌陷题公式区裁图修复
  python tools\pdf_fix.py scan <rid>   # 只看
  python tools\pdf_fix.py run  <rid>   # 落库
"""
import sys, os, re, json, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf
import parser as P

MEDIA = r"E:\jin\netclass\data\media"
MATH = re.compile(r'SymbolMT|CambriaMath|Cambria Math|MTExtra|MT Extra|Symbol|Euclid|MathType', re.I)
BR = re.compile(r'(?m)^\s*[ìíîï]\s*$')
OP = re.compile(r'[×÷]\s*[-−]\s*(?:[+＋]|[)）]|$)')
SYM = re.compile(r'[£Å´]')

def is_math(s):
    if MATH.search(s["font"]): return True
    return any(0xF020 <= ord(ch) <= 0xF0FF for ch in s["text"])

def spans_in(pg, rect):
    out = []
    for b in pg.get_text("dict", clip=rect)["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                if s["text"].strip(): out.append(s)
    return out

def qrect(blocks, seq, page_h):
    b = blocks.get(seq)
    if not b: return None
    pno = b["pno"]
    same = [v for k, v in blocks.items() if v["pno"] == pno]
    above = [v["y1"] for v in same if v["y1"] < b["y0"] - 1]
    below = [v["y0"] for v in same if v["y0"] > b["y0"] + 1]
    y0 = max(min(above) + 1, b["y0"] - 34) if above else max(6, b["y0"] - 34)
    y1 = b["y1"] + 2
    if below: y1 = min(y1, min(below) - 1)
    return pymupdf.Rect(max(6, b["x0"] - 8), max(6, y0), b["x1"] + 8, min(y1, page_h - 8)), pno

def bands(spans, gap=22):
    if not spans: return []
    ss = sorted(spans, key=lambda s: s["bbox"][1]); out = [[ss[0]]]
    for s in ss[1:]:
        if s["bbox"][1] - max(x["bbox"][3] for x in out[-1]) > gap: out.append([s])
        else: out[-1].append(s)
    return out

def broken(s):
    s = s or ''
    return bool(BR.search(s) or OP.search(s) or SYM.search(s))

def build(doc, blocks, seq):
    r = qrect(blocks, seq, doc[blocks[seq]["pno"]].rect.height)
    if not r: return None
    rect, pno = r
    pg = doc[pno]
    sp = spans_in(pg, rect)
    math = [s for s in sp if is_math(s)]
    if len(math) < 3: return None
    bs = [b for b in bands(math) if len(b) >= 2]
    if not bs: return None
    y0 = min(s["bbox"][1] for s in math); y1 = max(s["bbox"][3] for s in math)
    fx0 = min(s["bbox"][0] for s in math) - 2; fx1 = max(s["bbox"][2] for s in math) + 2
    pre, post = [], []
    for s in sp:
        if is_math(s): continue
        cy = (s["bbox"][1] + s["bbox"][3]) / 2
        if cy < y0 - 24 or cy > y1 + 24: continue     # 只要与公式同带的行
        cx = (s["bbox"][0] + s["bbox"][2]) / 2
        if cx < fx0: pre.append(s)
        elif cx > fx1: post.append(s)
    j = lambda ss: "".join(x["text"] for x in sorted(ss, key=lambda z: (round(z["bbox"][1]), z["bbox"][0]))).strip()
    return {"pg": pg, "bands": bs, "pre": j(pre), "post": j(post), "pno": pno, "rect": rect}

def stat_line(b):
    return f'pre[{b["pre"][:50]}] 【{len(b["bands"])}图】 post[{b["post"][:50]}]'

def run(rid, do_write):
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
    path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
    qs = c.execute("select id,seq,stem,images from questions where resource_id=? order by seq", (rid,)).fetchall()
    doc = pymupdf.open(path)
    blocks = P._pdf_blocks(doc)
    outdir = os.path.join(MEDIA, str(rid)); os.makedirs(outdir, exist_ok=True)
    fix = 0
    for qid, seq, stem, imgs in qs:
        if seq not in blocks or not broken(stem): continue
        b = build(doc, blocks, seq)
        if not b: print(f"  seq{seq} 跳过(非A类)"); continue
        pre, post = b["pre"], b["post"]
        if not (6 <= len(pre) <= 90): print(f"  seq{seq} 跳过(pre长度{len(pre)})"); continue
        if len(post) > 120: print(f"  seq{seq} 跳过(post过长{len(post)})"); continue
        names = []
        for i, bd in enumerate(b["bands"]):
            x0 = min(s["bbox"][0] for s in bd) - 2; x1 = max(s["bbox"][2] for s in bd) + 2
            yy0 = min(s["bbox"][1] for s in bd) - 2; yy1 = max(s["bbox"][3] for s in bd) + 2
            fn = f"f{rid}_{seq}_{i}.png"
            fp = os.path.join(outdir, fn)
            if not os.path.exists(fp):
                b["pg"].get_pixmap(clip=pymupdf.Rect(x0, yy0, x1, yy1), dpi=300).save(fp)
            names.append(fn)
        new = (pre + " " + " ".join("【IMG:%s】" % n for n in names) + (" " + post if post else "")).strip()
        print(f"  seq{seq} → {new[:110]}")
        if do_write:
            c.execute("update questions set stem=?, images=? where id=?",
                      (new, json.dumps(names, ensure_ascii=False), qid))
            fix += 1
    if do_write: c.commit()
    print(f"\n{'已写库' if do_write else '候选'} {fix if do_write else '见上'}")
    return fix

if __name__ == "__main__":
    run(int(sys.argv[2]), sys.argv[1] == "run")
