# -*- coding: utf-8 -*-
"""把 Word 公式对象里的私有区字符还原成能看懂的符号，并把丢掉的上下标补回来"""

import re

# MathType / Symbol 字体常用的私有区码位：库里存成 \uf028 这类字符，网页上就成了空白
PUA_MAP = {
    '\uf028': '(', '\uf029': ')', '\uf05b': '[', '\uf05d': ']',
    '\uf07b': '{', '\uf07d': '}',
    '\uf02d': '－', '\uf03d': '＝', '\uf02b': '＋', '\uf02a': '×', '\uf02f': '÷',
    '\uf03c': '＜', '\uf03e': '＞', '\uf02c': '，', '\uf02e': '．', '\uf03a': '：',
    '\uf03b': '；', '\uf0b7': '·', '\uf0d7': '×', '\uf0b1': '±',
    '\uf061': 'α', '\uf062': 'β', '\uf067': 'γ', '\uf064': 'δ', '\uf06c': 'λ',
    '\uf070': 'π', '\uf071': 'θ', '\uf0a3': '≤', '\uf0b3': '≥', '\uf0b9': '≠',
    '\uf0ae': '→', '\uf0de': '⇒', '\uf0a5': '∠', '\uf0b0': '°',
    '\uf0e5': '∑', '\uf0f2': '△', '\uf0b4': '×', '\uf0b8': '÷',
    # 排版用的“大括号”字形，是画分数线用的，直接去掉
    '\uf8eb': '', '\uf8ec': '', '\uf8ed': '',
    '\uf8f6': '', '\uf8f7': '', '\uf8f8': '',
    '\u239b': '', '\u239c': '', '\u239d': '',
    '\u239e': '', '\u239f': '', '\u23a0': '',
}
PUA_RE = re.compile('[' + ''.join(sorted(PUA_MAP)) + ']')
PUA_ANY = re.compile('[\uf020-\uf0ff\u239b-\u23a0\uf8eb-\uf8f8]')


def fix_symbols(text):
    """私有区字符 → 正常符号；剩余无法对应的私有区字符删掉，避免显示成空白"""
    if not text:
        return text
    text = PUA_RE.sub(lambda m: PUA_MAP[m.group(0)], text)
    text = PUA_ANY.sub('', text)
    return text


# 上标丢失：把 "）2"、"x2" 这类还原成平方、立方（只认紧跟在括号或单个字母后的 2/3）
SUP = re.compile(r'(\)|\uff09|[xyzabc])(2|3)(?![0-9A-Za-z])')
SUP_MAP = {'2': '²', '3': '³'}


def fix_power(text):
    if not text:
        return text

    def rep(m):
        base, d = m.group(1), m.group(2)
        # 括号后、单个变量后，才当成指数
        before = text[max(0, m.start() - 1):m.start()]
        if base in 'xyzabc' and before.isalpha() and before.isascii():
            return m.group(0)
        return base + SUP_MAP[d]

    text = SUP.sub(rep, text)
    # “（π−tan60°)0”这类零次方：把尾巴的 0 还原成上标
    text = re.sub(r'([)）])\s*0(?![0-9])', r'\1⁰', text)
    return text


def tidy(text):
    """收掉括号里多出来的空格：( x －1 )² → (x－1)²"""
    if not text:
        return text
    text = re.sub(r'(?<=[(（])\s+', '', text)
    text = re.sub(r'\s+(?=[)）])', '', text)
    text = re.sub(r' {2,}', ' ', text)
    return text


def normalize(text, math=True):
    if not text:
        return text
    text = fix_symbols(text)
    text = layout(text)
    if math:
        text = fix_power(text)
        text = tidy(text)
    return text

SUB_DIGITS = str.maketrans("0123456789", "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089")
SUP_DIGITS = str.maketrans("0123456789", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")
ORG_NUM = re.compile(r"^\s*([-\u2212]?)(\d{1,2})\s*$")


ELEM = set("H C N O S P F I B K V W U Na Mg Al Si Cl Ca Fe Cu Zn Ag Ba Mn".split())

SUB_DIGITS = str.maketrans("0123456789", "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089")
SUP_DIGITS = str.maketrans("0123456789", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")
ORG_NUM = re.compile(r"^\s*([-\u2212]?)(\d{1,2})\s*$")
ELEM_ONE = re.compile(r"(?<![A-Za-z0-9])([A-Z])(?![A-Za-z0-9])")
FORMULA = re.compile(r"[A-Za-z]{2,}(?=\s*[\uff0c,\u3001\u3002\uff1b;:\uff1a]|\s*$)")


def _attach_sub(prev, digits):
    """把掉下来的数字并成上一行里的下标，找不到合适位置返回 None"""
    body = digits.translate(SUB_DIGITS)
    for m in reversed(list(ELEM_ONE.finditer(prev))):
        if m.group(1) in ELEM:
            return prev[:m.end(1)] + body + prev[m.end(1):]
    hits = list(FORMULA.finditer(prev))
    if hits:
        m = hits[-1]
        return prev[:m.end()] + body + prev[m.end():]
    if prev and prev[-1].isascii() and prev[-1].isalpha():
        return prev + body
    return None


def layout(text):
    """收拾 Word 竖排排版掉下来的孤立数字碎片。

    H 2 → H₂（化学式下标）；“…)” + −1 → …⁻¹（负指数）；找不到落点的碎片直接删。
    """
    if "\n" not in text:
        return text
    out = []
    for ln in text.split("\n"):
        m = ORG_NUM.match(ln)
        if not m:
            out.append(ln)
            continue
        idx = None
        for i in range(len(out) - 1, -1, -1):
            if out[i].strip():
                idx = i
                break
        if idx is None:
            continue
        prev = out[idx].rstrip()
        num = m.group(2)
        if m.group(1):
            if prev and prev[-1] in ")\uff090123456789":
                out[idx] = prev + "\u207b" + num.translate(SUP_DIGITS)
            continue
        got = _attach_sub(prev, num)
        if got:
            out[idx] = got
    return "\n".join(out)
