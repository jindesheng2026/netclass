# -*- coding: utf-8 -*-
"""原型：PDF 字符级重建行 + 上下标归位（化学式 / 离子 / 指数）。
只打印对比，不写库。用法: python tools/_subsup_proto.py <pdf> [页数]
"""
import sys, collections, re
import pdfplumber

SUB = dict(zip("0123456789+-=()n", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₙ"))
SUP = dict(zip("0123456789+-=()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ"))


def rows_of(page):
    chars = [c for c in page.chars if c["text"].strip()]
    if not chars:
        return []
    sizes = collections.Counter(round(c["size"], 1) for c in chars)
    body = sizes.most_common(1)[0][0]
    main, small = [], []
    for c in chars:
        (main if c["size"] >= body * 0.86 else small).append(c)
    # 主体字符按 top 聚类
    main.sort(key=lambda c: (c["top"], c["x0"]))
    lines = []
    for c in main:
        placed = False
        if lines and abs(c["top"] - lines[-1]["top"]) <= body * 0.45:
            lines[-1]["chars"].append(c)
            placed = True
        if not placed:
            lines.append({"top": c["top"], "chars": [c]})
    for ln in lines:
        ln["base"] = min(x["top"] for x in ln["chars"])
        ln["bot"] = max(x["bottom"] for x in ln["chars"])
        ln["x0"] = min(x["x0"] for x in ln["chars"])
        ln["x1"] = max(x["x1"] for x in ln["chars"])
        ln["top"] = ln["base"]
    # 小字号字符挂到最近的主体行
    for c in small:
        best, bd = None, 1e9
        for ln in lines:
            if c["x0"] < ln["x0"] - 6 or c["x0"] > ln["x1"] + 6:
                continue
            d = min(abs(c["top"] - ln["bot"]), abs(c["top"] - ln["base"]))
            if d < bd:
                bd, best = d, ln
        if best is None or bd > body * 0.75:
            continue
        # 相对基线：明显低于基线 → 下标；高于基线 → 上标
        if c["top"] > best["base"] + body * 0.12:
            c["_k"] = "sub"
        elif c["bottom"] < best["bot"] - body * 0.05:
            c["_k"] = "sup"
        else:
            c["_k"] = "sub"
        best["chars"].append(c)

    out = []
    for ln in lines:
        cs = sorted(ln["chars"], key=lambda c: c["x0"])
        buf = []
        prev = None
        for c in cs:
            k = c.get("_k")
            t = c["text"]
            if k == "sub":
                t = "".join(SUB.get(ch, ch) for ch in t)
            elif k == "sup":
                t = "".join(SUP.get(ch, ch) for ch in t)
            if prev is not None and c["x0"] - prev["x1"] > body * 0.55 and buf and buf[-1] != " ":
                buf.append(" ")
            buf.append(t)
            prev = c
        out.append("".join(buf).strip())
    return out


def main():
    p = sys.argv[1]
    npages = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    with pdfplumber.open(p) as pdf:
        for i, page in enumerate(pdf.pages[:npages]):
            print("========== page %d ==========" % (i + 1))
            for r in rows_of(page):
                if r:
                    print(r)


if __name__ == "__main__":
    main()
