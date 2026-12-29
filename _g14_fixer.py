# -*- coding: utf-8 -*-
"""D440 修复器：A 尾部未闭合分数残片（=答案数值）；B 填空题干尾部缺空位与句号"""
import re

FRAC_TAIL = re.compile(u'\\s*[（(]\\s*[-﹣]?\\d+\\s*[）)]\\s*/\\s*[（(]\\s*[-﹣]?\\d+\\s*$')
A_END = re.compile(u'(为|是|面积|值|长|度|数)[\\s　]*$')
IMG_TAIL = re.compile(u'【(?:IMG|FIG):[^】]*】')
TERM = u'．。！？）)_＿%'


def _num(s):
    s = s.replace(u'（', '(').replace(u'）', ')').replace(u'﹣', '-').replace(u'　', '').replace(' ', '')
    return s


def frac_value(tail):
    """从 '(1)/(3' 提取 1/3"""
    m = re.search(u'[（(]\\s*([-﹣\\d]+)\\s*[）)]\\s*/\\s*[（(]\\s*([-﹣\\d]+)', tail)
    if not m:
        return None
    return '%s/%s' % (m.group(1).replace(u'﹣', '-'), m.group(2))


def ans_value(ans):
    a = _num((ans or '').strip()).rstrip(u'．。')
    a = a.lstrip('=').strip()
    return a


def fix(stem, answer, qtype):
    s = stem.rstrip()
    notes = []
    m = FRAC_TAIL.search(s)
    if m:
        frag = s[m.start():]
        v = frac_value(frag)
        av = ans_value(answer)
        if v and av and (v == av or v == av.replace(u'．', '')):
            left = s[:m.start()].rstrip()
            if left and not IMG_TAIL.search(left[-25:]) is None or left:
                if len(left) >= 12:
                    return left + u'　　．', ['A:' + frag.strip()], True
        notes.append('A-未改:' + frag.strip())
    if qtype == 'fill' and (answer or '').strip():
        if s and s[-1] not in TERM and not IMG_TAIL.search(s[-12:]) and A_END.search(s):
            if len(s) >= 12:
                return s + u'　　．', ['B'], True
    return stem, notes, False
