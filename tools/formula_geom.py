#!/usr/bin/env python3
"""公式裁图确定性识别器：几何分数线 + RapidOCR 字形识别。

原则：只认「水平分数线上下各有独立墨迹」或「单一高置信数学词元」，
且输出限定在高置信字符集；任何拿不准的情况一律返回 None，不猜测、不幻觉。
需要 rapidocr 3.x（本项目装在 .venv_vl 隔离环境），由 tools/formula_map_build.py 调用。
"""
import re

import numpy as np
from PIL import Image, ImageOps
from rapidocr import RapidOCR

_ENG = None
MATH_CHARS = set("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
                 "+-−=≠≤≥<>±×÷•·/()[]π∠△°%′∞√.,")
BAD_CHARS = set("，。；：、（）【】？！\"'《》")
NUMERIC_RE = re.compile(r"^\(?[\d.]+\)?/?\(?[\d.]+\)?$|^[\d.+\-=<>]+$")


def get_engine():
    global _ENG
    if _ENG is None:
        _ENG = RapidOCR()
    return _ENG


def ocr_crop(im, min_score=0.72):
    if im is None or im.width < 3 or im.height < 3:
        return None
    try:
        r = get_engine()(np.array(im.convert("RGB")), use_det=False)
    except Exception:
        return None
    if not hasattr(r, "txts") or not r.txts:
        return None
    txt = str(r.txts[0]).strip()
    score = float(r.scores[0]) if hasattr(r, "scores") and r.scores else 0.0
    if not txt or score < min_score:
        return None
    if any(c in BAD_CHARS or "\u4e00" <= c <= "\u9fff" for c in txt):
        return None
    if any(c not in MATH_CHARS and not c.isspace() for c in txt):
        return None
    return txt.replace("−", "-"), score


def norm_lin(s):
    return (s.replace("−", "-").replace("×", "*").replace("÷", "/")
             .replace("（", "(").replace("）", ")").replace(" ", ""))


def is_auto_verifiable(res):
    """自动核验档：仅纯数字/数字分式且置信度 ≥0.95，误识风险接近零。"""
    if not res or res.get("score", 0) < 0.95:
        return False
    return bool(NUMERIC_RE.match(res.get("linear", "")))


def parse(path):
    """返回 {'latex','linear','kind','score'} 或 None。"""
    try:
        im = Image.open(path).convert("RGB")
    except Exception:
        return None
    g = im.convert("L")
    bb = ImageOps.invert(g).getbbox()
    if not bb:
        return None
    pad = 4
    x0, y0, x1, y1 = (max(0, bb[0] - pad), max(0, bb[1] - pad),
                      min(g.width, bb[2] + pad), min(g.height, bb[3] + pad))
    im = im.crop((x0, y0, x1, y1))
    g = g.crop((x0, y0, x1, y1))
    w, h = g.size
    if w < 8 or h < 8:
        return None
    arr = np.array(g) < 160

    best = None
    for y in range(h):
        run = mx = 0
        for v in arr[y]:
            if v:
                run += 1
                mx = max(mx, run)
            else:
                run = 0
        if mx >= max(12, w * 0.42) and (best is None or mx > best[1]):
            best = (y, mx)
    if best:
        by, _blen = best
        ty = np.where(arr[:by, :].any(axis=1))[0]
        bys = np.where(arr[by + 1:, :].any(axis=1))[0]
        if len(ty) and len(bys) and ty[-1] >= by - 4 and bys[0] <= 4:
            im_top = im.crop((0, 0, w, max(1, int(ty[-1]) + 3)))
            im_bot = im.crop((0, int(by) + 1 + int(bys[0]) - 2, w,
                              min(h, int(by) + 1 + int(bys[-1]) + 3)))
            a, b = ocr_crop(im_top, 0.70), ocr_crop(im_bot, 0.70)
            if a and b:
                num, den = norm_lin(a[0]), norm_lin(b[0])
                if num and den and len(num) <= 14 and len(den) <= 14:
                    return {"latex": "\\frac{%s}{%s}" % (num, den),
                            "linear": "(%s)/(%s)" % (num, den),
                            "kind": "frac", "score": min(a[1], b[1])}
    if 0.28 <= w / float(h) <= 7.0:
        a = ocr_crop(im, 0.85)
        if a:
            txt = norm_lin(a[0])
            if txt and len(txt) <= 18 and re.match(
                    r"^[\w+\-−=≠≤≥<>±×*/()\[\]π∠△°%′∞.]+$", txt):
                return {"latex": txt, "linear": txt, "kind": "token", "score": a[1]}
    return None
