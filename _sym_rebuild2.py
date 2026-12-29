# -*- coding: utf-8 -*-
"""v5 实验：按字底 y1 聚行 + 分式横线合并 + 根号跨行覆盖
只处理「分子/分母被拆成两行」的分式，把它合成 (分子)/(分母) 整体 token，再让 √ 覆盖整块。
"""
import sys, statistics
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import pymupdf
from _pdf_sym_rebuild import fix, radical_boxes, abs_boxes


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


def h_segments(draws):
    """纯水平线段（rect 高度≈0），长 8~320，作为分式横线候选"""
    out = []
    for g in draws:
        if g["rect"].height > 1.2:
            continue
        for it in g["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if abs(a.y - b.y) < 1.0 and 8 <= abs(a.x - b.x) <= 320:
                out.append((min(a.x, b.x), max(a.x, b.x), (a.y + b.y) / 2))
    out.sort(key=lambda z: (round(z[2], 1), round(z[0], 1)))
    ded = []
    for t in out:
        if ded and abs(t[2] - ded[-1][2]) < 1 and abs(t[0] - ded[-1][0]) < 3:
            continue
        ded.append(t)
    return ded


def page_lines2(pdf_path, pno, doc=None):
    own = doc is None
    if own:
        doc = pymupdf.open(pdf_path)
    pg = doc[pno]
    draws = pg.get_drawings()
    rad = radical_boxes(draws)
    ab = abs_boxes(draws)
    hl = h_segments(draws)
    chars = raw_chars(pg)
    if not chars:
        if own:
            doc.close()
        return []
    base = statistics.median([c["size"] for c in chars])
    big = [c for c in chars if c["size"] >= base * 0.88]
    small = [c for c in chars if c["size"] < base * 0.88]

    # 行分组：按字底 y1（分式的分子/分母基线不同，不能用 cy）
    big.sort(key=lambda z: (z["y1"], z["x0"]))
    groups = []
    for ch in big:
        if groups and abs(ch["y1"] - groups[-1]["y1_max"]) <= 3.5:
            groups[-1]["chars"].append(ch)
            groups[-1]["y1_max"] = max(groups[-1]["y1_max"], ch["y1"])
            groups[-1]["y0"] = min(groups[-1]["y0"], ch["y0"])
            groups[-1]["y1"] = max(groups[-1]["y1"], ch["y1"])
        else:
            groups.append(dict(y1_max=ch["y1"], y0=ch["y0"], y1=ch["y1"], chars=[ch]))
    for ch in small:
        if not groups:
            groups.append(dict(y1_max=ch["y1"], y0=ch["y0"], y1=ch["y1"], chars=[ch]))
            continue
        g = min(groups, key=lambda x: abs((x["y0"] + x["y1"]) / 2 - ch["cy"]))
        if abs((g["y0"] + g["y1"]) / 2 - ch["cy"]) <= 10:
            g["chars"].append(ch)
            g["y0"] = min(g["y0"], ch["y0"]); g["y1"] = max(g["y1"], ch["y1"])
        else:
            groups.append(dict(y1_max=ch["y1"], y0=ch["y0"], y1=ch["y1"], chars=[ch]))

    # 分式合并：直接按横线的 x 区间取「上方行字符=分子、下方行字符=分母」
    fractions = []
    def has_han(s):
        return any(u'\u4e00' <= c <= u'\u9fff' for c in s)
    for (xl, xr, ly) in hl:
        cu = [c for c in chars if c['x1'] >= xl - 2 and c['x0'] <= xr + 2
              and ly - 22 <= c['y1'] <= ly + 2 and c['size'] >= base * 0.8]
        cd = [c for c in chars if c['x1'] >= xl - 2 and c['x0'] <= xr + 2
              and ly - 2 <= c['y0'] <= ly + 8 and c['size'] >= base * 0.8]
        if not cu or not cd:
            continue
        cu.sort(key=lambda z: z['x0']); cd.sort(key=lambda z: z['x0'])
        nu = u''.join(c['c'] for c in cu); nd = u''.join(c['c'] for c in cd)
        if has_han(nu) or has_han(nd):
            continue
        # 分子/分母宽度应与横线相当（排除下划线）
        wu = max(c['x1'] for c in cu) - min(c['x0'] for c in cu)
        wd = max(c['x1'] for c in cd) - min(c['x0'] for c in cd)
        if wu < 0.35 * (xr - xl) and wd < 0.35 * (xr - xl):
            continue
        tok = dict(c=u'(%s)/(%s)' % (nu, nd),
                   x0=min(min(c['x0'] for c in cu), xl), x1=max(max(c['x1'] for c in cd), xr),
                   y0=min(c['y0'] for c in cu), y1=max(c['y1'] for c in cd),
                   cy=ly, size=base, _frac=True)
        fractions.append((tok, cu, cd))

    if fractions:
        used = set()
        host = {}
        for tok, cu, cd in fractions:
            used.update(id(c) for c in cu + cd)
        for tok, cu, cd in fractions:
            # 挂到分子所在组
            g = None
            for gg in groups:
                if any(id(c) in [id(x) for x in gg['chars']] for c in cu[:1]):
                    g = gg; break
            if g is None:
                g = min(groups, key=lambda x: abs((x['y0'] + x['y1']) / 2 - tok['cy']))
            g['chars'].append(tok)
            g['y0'] = min(g['y0'], tok['y0']); g['y1'] = max(g['y1'], tok['y1'])
        for g in groups:
            g['chars'] = [c for c in g['chars'] if id(c) not in used or c.get('_frac')]
        groups = [g for g in groups if g['chars']]

    groups.sort(key=lambda g: (min(c["y0"] for c in g["chars"]), min(c["x0"] for c in g["chars"])))
    for g in groups:
        g["chars"].sort(key=lambda z: z["x0"])
        cs = g["chars"]
        y0min = min(c["y0"] for c in cs)
        # 根号：顶线 y 与本组 y0 对齐，x 落在组内 → 覆盖整段（可分式跨两行）
        for (x0, x1, ty, bb) in rad:
            if not (y0min - 4 <= ty <= y0min + 9):
                continue
            # 根号 x 区间覆盖分式 token 时，整块进根号（MathType 的根号 bbox 高度只到分子底，不可靠）
            fidx = [i for i, c in enumerate(cs) if c.get('_frac')]
            if fidx:
                c = cs[fidx[0]]
                inter = min(c['x1'], x1 + 4) - max(c['x0'], x0 - 3)
                base_w = min(c['x1'] - c['x0'], (x1 + 4) - (x0 - 3))
                if inter / max(base_w, 1e-6) >= 0.5:
                    idx = fidx
                else:
                    idx = None
            else:
                idx = None
            if idx is None:
                idx = [i for i, c in enumerate(cs) if c["x0"] >= x0 - 3 and c["x1"] <= x1 + 4]
            if not idx:
                idx = [i for i, c in enumerate(cs) if x0 - 3 <= c["x0"] <= x1 + 4]
            if idx:
                while len(idx) > 1 and cs[idx[-1]]["c"] in u',，.．;；、)）】。':
                    idx.pop()
                # 根号不圈汉字（MathType 的根号顶线常延伸到邻近文字上）
                if sum(1 for i in idx if any(u'\u4e00' <= ch <= u'\u9fff' for ch in cs[i]["c"])) > len(idx) // 2:
                    continue
                cs[idx[0]]["pre"] = cs[idx[0]].get("pre", "") + u"√("
                cs[idx[-1]]["post"] = cs[idx[-1]].get("post", "") + u")"
        for (xl, xr, yl, yr) in ab:
            if not (y0min - 3 <= yl <= y0min + 9 and yr - yl < 22):
                continue
            idx = [i for i, c in enumerate(cs) if xl - 1.5 <= c["x0"] and c["x1"] <= xr + 1.5]
            if idx:
                cs[idx[0]]["pre"] = cs[idx[0]].get("pre", "") + u"|"
                cs[idx[-1]]["post"] = cs[idx[-1]].get("post", "") + u"|"
        for i, c in enumerate(cs):
            if not i or c.get('_frac') or cs[i - 1].get('_frac'):
                continue
            if any(u'\u4e00' <= ch <= u'\u9fff' for ch in cs[i - 1]['c']):
                continue
            if c["size"] <= cs[i - 1]["size"] * 0.88 and c["y1"] < cs[i - 1]["y1"] - 1.5:
                c["pre"] = c.get("pre", "") + u"^"
    out = []
    for g in groups:
        s = u''.join(c.get("pre", "") + c["c"] + c.get("post", "") for c in g["chars"])
        out.append((min(c["cy"] for c in g["chars"]), s))
    if own:
        doc.close()
    out.sort(key=lambda z: z[0])
    return out


if __name__ == '__main__':
    import review_kit as RK
    pdf = RK.to_pdf(int(sys.argv[1]))
    pno = int(sys.argv[2]) - 1
    y0 = float(sys.argv[3]) if len(sys.argv) > 3 else -1e9
    y1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
    for cy, s in page_lines2(pdf, pno):
        if y0 <= cy <= y1:
            print('[y=%6.1f] %s' % (cy, s))
