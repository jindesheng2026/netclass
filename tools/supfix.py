# -*- coding: utf-8 -*-
"""上标还原判据（唯一实现，供刷新脚本与 golden 回归共用）
规则见 解析规则.md §69.3 / §69.8
"""
import re
IMG2 = re.compile(r'(【IMG:[^】]*】)')
SUPMAP = str.maketrans('0123456789', '\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')
BARE = re.compile(r'([A-Za-z])([0-9]{1,2})(?![0-9])')
SUPSET = set('\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079')


def sup_ctx(text):
    """卷文本 / 题文本 -> (上标字母集合, 下标字母集合)"""
    up = set((m.group(1), m.group(2)) for m in re.finditer(r'(.)([\u00b2\u00b3\u2074-\u2079])', text or ''))
    down = set(m.group(1) for m in re.finditer(r'(.)[\u2080-\u2089]', text or ''))
    return up, down


def fix_text(text, up, down=frozenset(), coef_tri=True):
    """返回 (新文本, 命中处数, 跳过原因 Counter)
    跳过：同字母下标冲突 / 几何点单大写 / 无系数三元形态(a2k)
    """
    import collections
    skip = collections.Counter()
    if not text:
        return text, 0, skip
    hit = [0]
    parts = IMG2.split(text)
    ii = [0]

    def rep(m):
        b, d = m.group(1), m.group(2)
        if d not in ('2', '3'):
            return m.group(0)
        p = parts[ii[0]]
        if b.isupper():
            j = m.start() - 1
            while j >= 0 and p[j] in ' \u3000':
                j -= 1
            if j < 0 or not p[j].isupper():
                skip['geo_point'] += 1
                return m.group(0)
        if b in down:
            skip['sub_conflict'] += 1
            return m.group(0)
        nxt = p[m.end()] if m.end() < len(p) else ''
        if nxt.isascii() and nxt.isalpha():   # 只对 ASCII 字母算三元形态；汉字紧跟(ax2叫)仍按上标处理
            k2 = m.start() - 1
            nxt2 = p[m.end() + 1] if m.end() + 1 < len(p) else ''
            coef = k2 >= 1 and p[k2 - 1].isdigit()
            # a2c² 这类：紧跟字母后面本身就是上标 -> 判为指数
            if not ((coef_tri and coef) or nxt2 in SUPSET):
                skip['tri_no_coef'] += 1
                return m.group(0)
        u = d.translate(SUPMAP)
        if (b, u) in up:
            hit[0] += 1
            return b + u
        skip['no_ctx'] += 1
        return m.group(0)

    out = []
    for k, p in enumerate(parts):
        ii[0] = k
        out.append(BARE.sub(rep, p) if k % 2 == 0 else p)
    return ''.join(out), hit[0], skip
