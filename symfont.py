# -*- coding: utf-8 -*-
"""符号字体码位还原（D259 第一步）

数学卷 PDF 里的 ＋ − × ÷ √ ≤ ≥ 等常用符号，多半是 Symbol 字体，
ToUnicode 缺失时取出来是私用区码位 U+F0XX（如 \\uf02b），
下游清洗会把它当乱码删掉 —— 于是 `0.4x＋0.90.03x` 这种粘连就出现了。

这里按 Adobe Symbol 标准编码做 0xXX → Unicode 还原，只映射高置信码位，
认不出的保持原样（不猜、不删），由质检统计 pua_unmapped。
"""
import re

PUA = re.compile(r'[\ue000-\uf8ff]')

BASE = {0x20: ' ', 0x21: '!', 0x22: '∀', 0x23: '#', 0x24: '∃', 0x25: '%', 0x26: '&',
        0x27: '′', 0x28: '(', 0x29: ')', 0x2A: '∗', 0x2B: '+', 0x2C: ',', 0x2D: '−',
        0x2E: '.', 0x2F: '/', 0x3A: ':', 0x3B: ';', 0x3C: '<', 0x3D: '=', 0x3E: '>',
        0x3F: '?', 0x40: '≅', 0x5B: '[', 0x5C: '∖', 0x5D: ']', 0x5E: '⊥', 0x5F: '_',
        0x60: '‾', 0x7B: '{', 0x7C: '|', 0x7D: '}', 0x7E: '∼'}
BASE.update({c: chr(c) for c in range(0x30, 0x3A)})          # 数字
BASE.update({c: chr(c) for c in range(0x41, 0x5B)})          # 大写
BASE.update({c: chr(c) for c in range(0x61, 0x7B)})          # 小写
BASE.update({
    0xA0: '€', 0xA1: 'ϒ', 0xA2: '′', 0xA3: '≤', 0xA4: '⁄', 0xA5: '∞', 0xA6: '♠',
    0xA7: '♣', 0xA8: '♦', 0xA9: '♥', 0xAB: '←', 0xAC: '↑', 0xAD: '→', 0xAE: '↓',
    0xB0: '°', 0xB1: '±', 0xB2: '″', 0xB3: '≥', 0xB4: '×', 0xB5: '∝', 0xB6: '∂',
    0xB7: '•', 0xB8: '÷', 0xB9: '≠', 0xBA: '≡', 0xBB: '≈', 0xBC: '…',
    0xC0: 'ℵ', 0xC1: 'ℑ', 0xC2: 'ℜ', 0xC3: '℘', 0xC4: '⊗', 0xC5: '⊕', 0xC6: '∅',
    0xC7: '∩', 0xC8: '∪', 0xC9: '⊃', 0xCA: '⊇', 0xCB: '⊄', 0xCC: '⊂', 0xCD: '⊆',
    0xCE: '∈', 0xCF: '∉', 0xD0: '∠', 0xD1: '∇', 0xD5: '∏', 0xD6: '√', 0xD7: '⋅',
    0xD8: '¬', 0xD9: '∧', 0xDA: '∨', 0xDB: '⇔', 0xDC: '⇐', 0xDD: '⇑', 0xDE: '⇒',
    0xDF: '⇓', 0xE0: '⟨', 0xE1: '⟩', 0xE2: '◊', 0xE5: '∑', 0xF2: '∫',
})
SYMBOL = BASE


def is_symbol_font(font):
    f = (font or '').lower()
    return any(k in f for k in ('symbol', 'mtextra', 'wingdings', 'dingbat'))


def fix(font, s, unknown=None):
    """把一段 span 文本里的私用区码位还原成真字符。
    不在 Symbol 字体里也扫一遍 —— CambriaMath 等也会给 U+F0XX。"""
    if not s or not PUA.search(s):
        return s
    out = []
    for ch in s:
        o = ord(ch)
        if 0xF000 <= o <= 0xF0FF:
            m = SYMBOL.get(o - 0xF000)
            if m:
                out.append(m)
                continue
            if unknown is not None:
                unknown.append(o)
        out.append(ch)
    return ''.join(out)


def unmapped(s):
    """还原后还剩的私用区字符"""
    return [hex(ord(c)) for c in (s or '') if 0xE000 <= ord(c) <= 0xF8FF]
