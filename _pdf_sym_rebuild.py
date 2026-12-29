# -*- coding: utf-8 -*-
"""根号/绝对值/上标：从 PDF 矢量图元重建（v4）
根号=drawings 里「顶部水平线+下行斜线尖+小钩」；绝对值=两条等高细竖线；
上标=字号 ≤ 前字 0.88 倍且基线更高。可 import：
    from _pdf_sym_rebuild import page_lines
    lines = page_lines(pdf, pno)   # [(cy, text), ...]
"""
import sys, statistics
import pymupdf

SYM = {0xF02D: "-", 0xF02B: "+", 0xF03D: "=", 0xF03C: "<", 0xF03E: ">",
       0xF0B7: "*", 0xF0A5: "·", 0xF0D6: "√", 0xF0A3: "≤", 0xF0B3: "≥",
       0xF0B9: "≠", 0xF0AE: "→", 0xF0A2: "'"}


def fix(c):
    o = ord(c[0])
    if 0xF000 <= o <= 0xF0FF:
        return SYM.get(o, chr(o - 0xF000))
    return c


def segs(g):
    return [it for it in g["items"] if it[0] == "l"]


def radical_boxes(draws):
    out = []
    for g in draws:
        bb = g["rect"]
        if not (9 <= bb.height <= 34 and 6 <= bb.width <= 420):
            continue
        ss = segs(g)
        if len(ss) < 2:
            continue
        tops = []
        for it in ss:
            a, b = it[1], it[2]
            if abs(a.y - b.y) < 0.9 and abs(a.x - b.x) >= 5:
                tops.append((min(a.x, b.x), max(a.x, b.x), a.y))
        if not tops:
            continue
        slash = [it for it in ss
                 if abs(it[1].y - it[2].y) > 2.0 and abs(it[1].x - it[2].x) > 0.8]
        if not slash:
            continue
        t = max(tops, key=lambda z: z[1] - z[0])
        x0, x1, ty = t
        if abs(ty - bb.y0) > 5:
            continue
        if (x1 - x0) < 0.5 * bb.width:
            continue
        if any(it[1].x <= x0 + 4 or it[2].x <= x0 + 4 for it in slash):
            out.append((x0, x1, ty, bb))
    out.sort(key=lambda z: (round(z[2], 1), round(z[0], 1)))
    ded = []
    for t in out:
        if ded and abs(t[2] - ded[-1][2]) < 2 and abs(t[0] - ded[-1][0]) < 4 and abs(t[1] - ded[-1][1]) < 4:
            continue
        ded.append(t)
    return ded


def abs_boxes(draws):
    vs = []
    for g in draws:
        for it in g["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if abs(a.x - b.x) < 0.8 and 9 <= abs(a.y - b.y) <= 40:
                vs.append((min(a.y, b.y), max(a.y, b.y), a.x))
    vs.sort()
    out, used = [], set()
    for i, (y0, y1, x) in enumerate(vs):
        if i in used:
            continue
        h = y1 - y0
        for j in range(i + 1, len(vs)):
            y0b, y1b, xb = vs[j]
            hb = y1b - y0b
            if abs(h - hb) > 0.25 * max(h, hb):
                continue
            ov = min(y1, y1b) - max(y0, y0b)
            if ov >= 0.85 * min(h, hb) and 4 <= xb - x <= 300:
                out.append((x, xb, y0, y1))
                used.add(i)
                used.add(j)
                break
    return out


def page_lines(pdf_path, pno, doc=None):
    """返回 [(cy, text)]，text 已把 √ / | / ^ 回插到字符流里"""
    own = doc is None
    if own:
        doc = pymupdf.open(pdf_path)
    pg = doc[pno]
    draws = pg.get_drawings()
    rad = radical_boxes(draws)
    ab = abs_boxes(draws)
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
    if not chars:
        if own:
            doc.close()
        return []
    base = statistics.median([c["size"] for c in chars])
    big = [c for c in chars if c["size"] >= base * 0.88]
    small = [c for c in chars if c["size"] < base * 0.88]
    big.sort(key=lambda z: (z["cy"], z["x0"]))
    lines = []
    for ch in big:
        if lines and abs(ch["cy"] - lines[-1]["cy"]) <= 4.2:
            L = lines[-1]
            L["chars"].append(ch)
            L["cy"] = L["cy"] * 0.7 + ch["cy"] * 0.3
        else:
            lines.append(dict(cy=ch["cy"], chars=[ch]))
    for ch in small:
        if not lines:
            lines.append(dict(cy=ch["cy"], chars=[ch]))
            continue
        L = min(lines, key=lambda x: abs(x["cy"] - ch["cy"]))
        if abs(L["cy"] - ch["cy"]) <= 12:
            L["chars"].append(ch)
        else:
            lines.append(dict(cy=ch["cy"], chars=[ch]))
    for L in lines:
        L["chars"].sort(key=lambda z: z["x0"])
        cs = L["chars"]
        y0min = min(c["y0"] for c in cs)
        for (x0, x1, y, bb) in rad:
            if not (y0min - 4 <= y <= y0min + 9):
                continue
            idx = [i for i, c in enumerate(cs) if c["x0"] >= x0 - 3 and c["x1"] <= x1 + 4]
            if not idx:
                idx = [i for i, c in enumerate(cs) if x0 - 3 <= c["x0"] <= x1 + 4]
            if idx:
                while len(idx) > 1 and cs[idx[-1]]["c"] in u',，.．;；、)）】。':
                    idx.pop()
                cs[idx[0]]["pre"] = cs[idx[0]].get("pre", "") + "√("
                cs[idx[-1]]["post"] = cs[idx[-1]].get("post", "") + ")"
        for (xl, xr, yl, yr) in ab:
            if not (y0min - 3 <= yl <= y0min + 9 and yr - yl < 22):
                continue
            idx = [i for i, c in enumerate(cs) if xl - 1.5 <= c["x0"] and c["x1"] <= xr + 1.5]
            if idx:
                cs[idx[0]]["pre"] = cs[idx[0]].get("pre", "") + "|"
                cs[idx[-1]]["post"] = cs[idx[-1]].get("post", "") + "|"
        for i, c in enumerate(cs):
            if i and c["size"] <= cs[i - 1]["size"] * 0.88 and c["y1"] < cs[i - 1]["y1"] - 1.5:
                c["pre"] = c.get("pre", "") + "^"
    out = []
    for L in lines:
        out.append((L["cy"], "".join(c.get("pre", "") + c["c"] + c.get("post", "") for c in L["chars"])))
    if own:
        doc.close()
    return out


def main():
    pdf, pno = sys.argv[1], int(sys.argv[2]) - 1
    y0 = float(sys.argv[3]) if len(sys.argv) > 3 else -1
    y1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
    doc = pymupdf.open(pdf)
    lines = page_lines(pdf, pno, doc)
    print("== page %d: 行 %d, √ %d, | | %d ==" % (
        pno + 1, len(lines),
        sum(l[1].count("√") for l in lines),
        sum(l[1].count("|") for l in lines) // 2))
    for cy, s in lines:
        if y0 <= cy <= y1:
            print("[y=%.0f] %s" % (cy, s))
    doc.close()


if __name__ == "__main__":
    main()
