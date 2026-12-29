# -*- coding: utf-8 -*-
"""PDF 塌陷题：公式区裁图 + 题干重建  v3
  python tools\pdf_rebuild.py scan|run <rid> [--force seqs]
"""
import sys, os, re, json, csv, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass\tools")
import pymupdf
import parser as P
import pdf_clean as CL

MEDIA = r"E:\jin\netclass\data\media"
EXP = r"E:\jin\netclass\data\export"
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

def qrect(blocks, seq, page_h, page_w=595):
    b = blocks.get(seq)
    if not b: return None
    pno = b["pno"]
    same = [v for k, v in blocks.items() if v["pno"] == pno]
    above = [v["y1"] for v in same if v["y1"] < b["y0"] - 1]
    below = [v["y0"] for v in same if v["y0"] > b["y0"] + 1]
    y0 = max(min(above) + 1, b["y0"] - 34) if above else max(6, b["y0"] - 34)
    y1 = b["y1"] + 2
    if below: y1 = min(y1, min(below) - 1)
    return pymupdf.Rect(max(6, b["x0"] - 8), max(6, y0), min(page_w - 6, b["x1"] + 60), min(y1, page_h - 8)), pno

def bands(spans, gap=22):
    if not spans: return []
    ss = sorted(spans, key=lambda s: s["bbox"][1]); out = [[ss[0]]]
    for s in ss[1:]:
        if s["bbox"][1] - max(x["bbox"][3] for x in out[-1]) > gap: out.append([s])
        else: out[-1].append(s)
    return out

def _pure_math_text(t):
    t = (t or "").strip()
    if not t: return False
    if re.search(r"[\u4e00-\u9fff]", t): return False
    return bool(re.fullmatch(r"[0-9A-Za-z+\-\u2212\u00d7\u00f7=<>\u2265\u2264\u2260\u00b1\u00b7.,;:()\[\]/{}\u00a0 ]+", t))

def grow_band(bd, sp, near=14):
    """只向右吸收紧邻的纯数学字符（数字/字母/运算符），不吞中文正文"""
    by0 = min(s["bbox"][1] for s in bd); by1 = max(s["bbox"][3] for s in bd)
    x0 = min(s["bbox"][0] for s in bd); x1 = max(s["bbox"][2] for s in bd)
    others = sorted([s for s in sp if s not in bd
                     and _pure_math_text(s["text"])
                     and not (s["bbox"][3] <= by0 + 1 or s["bbox"][1] >= by1 - 1)],
                    key=lambda z: z["bbox"][0])
    for _ in range(4):
        ext = [s for s in others if 0 <= s["bbox"][0] - x1 < near or 0 <= x0 - s["bbox"][2] < near]
        if not ext: break
        x1 = max([x1] + [s["bbox"][2] for s in ext])
        x0 = min([x0] + [s["bbox"][0] for s in ext])
        others = [s for s in others if s not in ext]
    return x0, x1, by0, by1

def broken(s):
    s = s or ''
    return bool(BR.search(s) or OP.search(s) or SYM.search(s))

def rebuild(doc, blocks, seq):
    _pg = doc[blocks[seq]["pno"]]
    r = qrect(blocks, seq, _pg.rect.height, _pg.rect.width)
    if not r: return None, '无题块'
    rect, pno = r
    pg = doc[pno]
    sp = spans_in(pg, rect)
    math = [s for s in sp if is_math(s)]
    if len(math) < 3: return None, 'B类'
    bs = [b for b in bands(math) if len(b) >= 2]
    if len(bs) > 1:
        bs = [b for b in bs if max(s["bbox"][2] for s in b) - min(s["bbox"][0] for s in b) >= 42]
    if not bs: return None, '无有效带'
    boxes = [grow_band(b, sp) for b in bs]
    y0 = min(b[2] for b in boxes); y1 = max(b[3] for b in boxes)
    fx0 = min(b[0] for b in boxes) - 2; fx1 = max(b[1] for b in boxes) + 2
    pre, post = [], []
    for s in sp:
        cy = (s["bbox"][1] + s["bbox"][3]) / 2
        if cy < y0 - 24 or cy > y1 + 24: continue
        cx = (s["bbox"][0] + s["bbox"][2]) / 2
        if cx < fx0: pre.append(s)
        elif cx > fx1: post.append(s)
    j = lambda ss: "".join(x["text"] for x in sorted(ss, key=lambda z: (round(z["bbox"][1]), z["bbox"][0]))).strip()
    ok, why = CL.judge(j(pre), j(post), seq)
    if not ok: return None, why
    return {"pg": pg, "boxes": boxes, "pre": ok[0], "post": ok[1]}, None

def run(rid, write, force=None):
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
    path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
    qs = c.execute("select id,seq,stem from questions where resource_id=? order by seq", (rid,)).fetchall()
    doc = pymupdf.open(path); blocks = P._pdf_blocks(doc)
    outdir = os.path.join(MEDIA, str(rid)); os.makedirs(outdir, exist_ok=True)
    rows, fix, skip = [], 0, 0
    for qid, seq, stem in qs:
        if seq not in blocks: continue
        if not (broken(stem) or (force and seq in force)): continue
        b, why = rebuild(doc, blocks, seq)
        if not b:
            print(f"  seq{seq} 跳过({why})"); skip += 1; continue
        names = []
        for i, (x0, x1, yy0, yy1) in enumerate(b["boxes"]):
            fn = f"f{rid}_{seq}_{i}.png"; fp = os.path.join(outdir, fn)
            b["pg"].get_pixmap(clip=pymupdf.Rect(x0 - 10, yy0 - 3, x1 + 10, yy1 + 3), dpi=300).save(fp)
            names.append(fn)
        new = (b["pre"] + " " + " ".join("【IMG:%s】" % n for n in names) + (" " + b["post"] if b["post"] else "")).strip()
        print(f"  seq{seq} → {new[:120]}")
        rows.append([qid, rid, seq, (stem or '').replace("\n", " / ")[:150], new])
        if write:
            c.execute("update questions set stem=?, images=? where id=?",
                      (new, json.dumps(names, ensure_ascii=False), qid))
            fix += 1
    if write:
        c.commit()
        p = os.path.join(EXP, "PDF公式裁图_%d.csv" % rid)
        with open(p, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(["题id", "卷id", "seq", "原题干", "新题干"]); w.writerows(rows)
        print(f"\n已写库 {fix} 题，跳过 {skip}")
    return fix

if __name__ == "__main__":
    mode, rid = sys.argv[1], int(sys.argv[2])
    force = None
    if "--force" in sys.argv:
        force = set(int(x) for x in sys.argv[sys.argv.index("--force") + 1].split(","))
    run(rid, mode == "run", force)
