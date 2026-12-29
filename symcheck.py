# -*- coding: utf-8 -*-
"""符号在位校验（不做重建，只做判定）
PDF 里的 √ / | 是矢量图元，可以数得准。判据：
    某题在原卷页面区间内有 n 个矢量根号，而库内题干 √ 数为 0 → 根号确实丢了。
用法：
    import symcheck
    n, m = symcheck.count_in(page, y0, y1)      # 该 y 区间的 √ 数与 | | 对数
    ok, detail = symcheck.judge(page, y0, y1, stem)
"""
import pymupdf
from _pdf_sym_rebuild import radical_boxes, abs_boxes


def page_syms(page):
    d = page.get_drawings()
    return radical_boxes(d), abs_boxes(d)


def count_in(page, y0, y1):
    rad, ab = page_syms(page)
    n = sum(1 for (x0, x1, y, bb) in rad if y0 <= y <= y1)
    m = sum(1 for (xl, xr, yl, yr) in ab if y0 <= yl <= y1)
    return n, m


def judge(page, y0, y1, stem):
    """返回 (status, detail)：status ∈ {'ok','lost','suspect'}"""
    n, m = count_in(page, y0, y1)
    s_sq = (stem or u'').count(u'√')
    s_ab = (stem or u'').count(u'|')
    if n >= 1 and s_sq == 0:
        return 'lost', u'卷面 %d 个根号，题干 0 个' % n
    if n >= 1 and s_sq < n:
        return 'suspect', u'卷面 %d 个根号，题干 %d 个' % (n, s_sq)
    if m >= 1 and s_ab == 0:
        return 'suspect', u'卷面 %d 对绝对值竖线，题干 0 个' % m
    return 'ok', u''
