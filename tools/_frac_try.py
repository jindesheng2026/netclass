# -*- coding: utf-8 -*-
"""分式重建引擎（试点）：按 PDF 坐标把上下拆行的分子/分母合回线性分式
用法：python _frac_try.py <rid> <seq>
"""
import os, re, sys, json
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
import sqlite3

SMALL = 9.6          # 分式字号上限（正文 10.5）
DY_MIN, DY_MAX = 9.0, 13.5   # 分子到分母的纵向间距

def page_spans(page):
    d = page.get_text("dict")
    out = []
    for b in d["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"]
                if not t.strip():
                    continue
                out.append({"x0": s["bbox"][0], "y0": s["bbox"][1], "x1": s["bbox"][2], "y1": s["bbox"][3],
                            "sz": round(s["size"], 2), "t": t})
    return out

def cx(s):
    return (s["x0"] + s["x1"]) / 2.0

def build(spans, y_lo, y_hi):
    """把 y_lo~y_hi 区间的 span 重建成行文本，上下重叠的分子/分母合成 a/b"""
    sub = [s for s in spans if y_lo <= s["y0"] <= y_hi]
    used = set()
    fracs = []   # (y位置, x位置, 文本)
    for i, s in enumerate(sub):
        if s["sz"] > SMALL or i in used:
            continue
        # 找分母：字号也小，x 中心接近，y 差在窗口内
        best = None
        for j, t in enumerate(sub):
            if j == i or j in used or t["sz"] > SMALL:
                continue
            dy = t["y0"] - s["y0"]
            if not (DY_MIN <= dy <= DY_MAX):
                continue
            dx = abs(cx(t) - cx(s))
            if dx <= max(6.0, min(s["x1"] - s["x0"], t["x1"] - t["x0"]) * 0.6):
                best = t
                break
        if best:
            num = s["t"].strip()
            den = best["t"].strip()
            used.add(i); used.add(j if best else -1)
            for k, tt in enumerate(sub):
                if tt is best:
                    used.add(k)
            if len(den) > 1 or not re.fullmatch(r"[A-Za-z0-9]", den):
                den = "(%s)" % den
            fracs.append({"y": s["y0"], "x": s["x0"], "t": "%s/%s" % (num, den)})

    # 剩余普通 span 按 (y, x) 拼行
    rows, cur, cy = [], {}, None
    for k, s in enumerate(sub):
        if k in used:
            continue
        y = s["y0"]
        if cy is None or abs(y - cy) > 6.5:
            if cur:
                rows.append(cur)
            cur = {"y": y, "items": []}
            cy = y
        cur["items"].append((s["x0"], s["t"]))
    if cur:
        rows.append(cur)
    for f in fracs:
        placed = False
        for r in rows:
            if abs(f["y"] - r["y"]) <= 6.5:
                r["items"].append((f["x"], f["t"]))
                placed = True
                break
        if not placed:
            rows.append({"y": f["y"], "items": [(f["x"], f["t"])]})
    rows.sort(key=lambda r: r["y"])
    out = []
    for r in rows:
        r["items"].sort(key=lambda z: z[0])
        out.append("".join(t for _, t in r["items"]))
    return out

if __name__ == "__main__":
    rid, seq = int(sys.argv[1]), int(sys.argv[2])
    c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
    q = c.execute("SELECT * FROM questions WHERE resource_id=? AND seq=?", (rid, seq)).fetchone()
    res = c.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()
    pdf = res["path"]
    print("题", q["id"], "卷", rid, "#", seq, "PDF", os.path.basename(pdf))
    doc = fitz.open(pdf)
    key = "（%s·" % q["stem"][1:5]
    print("定位锚:", key)
    for i, page in enumerate(doc):
        t = page.get_text()
        if q["stem"][:18].replace("\n", "")[:10] not in t.replace("\n", ""):
            continue
        print("--- 命中第 %d 页 ---" % i)
        sp = page_spans(page)
        # 用题号锚定区间
        lines = build(sp, 0, 9999)
        for ln in lines:
            print(ln)
        break
