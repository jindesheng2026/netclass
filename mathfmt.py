# -*- coding: utf-8 -*-
"""把线性化的公式文本排成 HTML：分数堆叠、根号带横线。

题库里大量题目是 docx 公式对象转成的线性文本：
    √(18)-√(8)+√((1)/(2))      → 根号里套分数
    √(5(1)/(3))                 → 根号里套带分数 5⅓
    (4√(3))/(3)                 → 分数
直接上屏时括号层层嵌套，读不出原式（#1784621）。

只做两件事：
  1. (A)/(B)  → 上下堆叠的分数
  2. √(X)     → 根号符号 + 上划线
互相嵌套（√((1)/(2))、√(5(1)/(3))）按括号配对递归处理。

保守边界：A、B 里出现换行、中文、或配平不上的括号，一律原样返回，不猜。
"""

import re

_OPEN = '(（'
_CLOSE = ')）'


def _match(s, i):
    """s[i] 是左括号，返回配对的右括号下标；配不上返回 -1"""
    depth = 0
    for j in range(i, len(s)):
        c = s[j]
        if c in _OPEN:
            depth += 1
        elif c in _CLOSE:
            depth -= 1
            if depth == 0:
                return j
    return -1


def _wrap_frac(a, b):
    return ('<span class="mfrac"><span class="mnum">%s</span>'
            '<span class="mden">%s</span></span>' % (a, b))


def _convert(s, depth=0, in_rad=False):
    if depth > 6:
        return s
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        # 根号 √(X)
        if c == '√' and i + 1 < n and s[i + 1] in _OPEN:
            j = _match(s, i + 1)
            if j > i:
                # 根号内一律用行内写法：堆叠分数会把根号撑成两行高，
                # 根号符号只覆盖上半行，视觉上「√5」和下面的「1/3」脱开（#1784621 首版）
                inner = _convert(s[i + 2:j], depth + 1, in_rad=True)
                # 根号里是分数时补一对括号：√(1/3)、√(5 1/3)、√(9/2)。
                # 不补的话「√5 1/3」会被读成 √5 乘以 1/3（#1784621）
                if 'mslash' in inner and not re.match(r'^<span class="mslash">.*</span>$', inner):
                    inner = '(%s)' % inner
                out.append('<span class="mrad"><span class="msym">√</span>'
                           '<span class="mradic">%s</span></span>' % inner)
                i = j + 1
                continue
        # 分数 (A)/(B)
        if c in _OPEN:
            j = _match(s, i)
            if j > i and j + 1 < n and s[j + 1] == '/':
                k = j + 2
                if k < n and s[k] in _OPEN:
                    m = _match(s, k)
                    if m > k:
                        a = _convert(s[i + 1:j], depth + 1, in_rad)
                        b = _convert(s[k + 1:m], depth + 1, in_rad)
                        if a.strip() and b.strip() and '\n' not in a + b:
                            if in_rad:
                                # 带分数 5(1)/(3) 表示 5⅓：不留空格会拼成「51/3」，
                                # 被读成五十一分之三（#1784621）
                                prev = out[-1] if out else ''
                                gap = '&nbsp;' if re.search(r'[0-9A-Za-z\)\]]$', prev) else ''
                                out.append('%s<span class="mslash">%s/%s</span>' % (gap, a, b))
                            else:
                                out.append(_wrap_frac(a, b))
                            i = m + 1
                            continue
        out.append(c)
        i += 1
    return ''.join(out)


def mathify(text):
    """入口：整段文本里所有可识别的线性公式转 HTML，其余原样"""
    if not text or ('√(' not in text and ')/(' not in text):
        return text
    # 先把已有 HTML 标签（<img style="...min(100%,320px)..."> 这类带括号的）挖出来，
    # 免得里面的括号参与配对
    tags = []

    def _stash(m):
        tags.append(m.group(0))
        return '\x00%d\x00' % (len(tags) - 1)

    s = re.sub(r'<[^>]{0,400}>', _stash, text)
    s = '\n'.join(_convert(line) for line in s.split('\n'))
    return re.sub(r'\x00(\d+)\x00', lambda m: tags[int(m.group(1))], s)


CSS = """
.mfrac{display:inline-flex;flex-direction:column;vertical-align:-0.55em;text-align:center;
  margin:0 0.12em;line-height:1.12;font-size:0.94em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.18em}
.mden{padding:0 0.18em}
.mrad{display:inline-block;vertical-align:middle;line-height:1}
.mradic{border-top:1px solid currentColor;padding:0 0.12em 0 0.04em;
  margin-left:-0.06em;display:inline-block}
"""


if __name__ == '__main__':
    tests = [
        "计算: √(12)-√(5(1)/(3))-√(27)+√((1)/(3))",
        "计算： √(18)-√(8)+√((1)/(2))",
        "计算： √((9)/(2))-√((1)/(2))",
        "2√(3)-(4√(3))/(3)-3√(3)+(√(3))/(3)",
        "在四棱锥中，PA= √(2) ,BC=2 √(2)",
        "正常文本（无公式）",
    ]
    for t in tests:
        print("IN :", t)
        print("OUT:", mathify(t))
        print()
