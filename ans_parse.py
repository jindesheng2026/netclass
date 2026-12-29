# -*- coding: utf-8 -*-
"""答案页解析器：识别常见「卷末参考答案」排布，返回 {题号: 答案}

支持 4 种写法：
  A 逐题展开  1.（2分）【答案】…【解析】…
  B 题号表    题号 1 2 3 … / 答案 B B D …
  C 横排罗列  1.B 2.C 3.D …
  D 无分数式  1.【答案】…（无「（2分）」）
"""
import re

NOISE = re.compile(r'作业帮教育科技[^\n]*|物理试题 第\d+页（共\d+页）|第\d+页[（(]共\d+页[）)]')
CIRCLED = re.compile(r'[\ufe00-\ufe2f\u200b-\u200f\u2060]')


def _clean(t):
    return CIRCLED.sub('', NOISE.sub('', t))


def answer_region(txt):
    """尽量定位到答案区（取最后一次出现的「参考答案」/「答案」且位于文本后半）"""
    for key in ('参考答案', '答案'):
        idx = txt.rfind(key)
        if idx > len(txt) * 0.45:
            return txt[idx:]
    return ''


A = re.compile(r'(?m)^\s*(\d{1,2})\s*[．.、]\s*[（(]\s*\d+\s*分\s*[）)]')
D = re.compile(r'(?m)^\s*(\d{1,2})\s*[．.、]\s*(?=【答案】)')
C = re.compile(r'(?<!\d)(\d{1,2})\s*[．.]\s*([A-DＡ-Ｄ])(?![\u4e00-\u9fa5A-Za-z])')
TABLE_H = re.compile(r'题\s*号[\s\S]{0,80}?答\s*案')


def parse(txt, min_n=3):
    """返回 (格式, {题号: 答案}, {题号: 解析})"""
    reg = _clean(answer_region(txt))
    if not reg:
        return ('无答案区', {}, {})
    # A / D：逐题【答案】
    marks = list(A.finditer(reg))
    fmt = 'A'
    if len(marks) < 3:
        marks = list(D.finditer(reg))
        fmt = 'D'
    if len(marks) >= max(min_n, 2):
        ans, jx = {}, {}
        for k, m in enumerate(marks):
            no = int(m.group(1))
            end = marks[k + 1].start() if k + 1 < len(marks) else len(reg)
            seg = reg[m.end():end]
            i = seg.find('【答案】')
            if i < 0:
                continue
            seg = seg[i + 4:]
            cut = len(seg)
            for mk in ('【解析】', '【点评】', '【分析】', '【点睛】'):
                j = seg.find(mk)
                if 0 <= j < cut:
                    cut = j
            a = seg[:cut].strip()
            j2 = len(seg)
            for mk in ('【解析】', '【分析】'):
                j = seg.find(mk)
                if 0 <= j < j2:
                    j2 = j
            body = ''
            if j2 < len(seg):
                body = seg[j2 + 4:]
                for mk in ('【点评】', '【点睛】'):
                    j3 = body.find(mk)
                    if j3 >= 0:
                        body = body[:j3]
                body = body.strip()
            m2 = re.search(r'故答案为[:：]', a)
            if m2 and m2.start() > 0:
                body = (a[:m2.start()].strip() + '\n' + body).strip()
                a = a[m2.end():].strip()
            a = re.sub(r'\s*\n\s*', '\n', a).strip()
            if no not in ans and a:
                ans[no] = a
                jx[no] = body
        if len(ans) >= max(min_n, 2):
            return (fmt, ans, jx)
    # B：题号/答案 对照表
    h = TABLE_H.search(reg)
    if h:
        seg = reg[h.end():h.end() + 1500]
        toks = re.findall(r'\d{1,2}|[A-DＡ-Ｄ]|[√×对错]', seg)
        ans = {}
        pend = None
        for t in toks:
            if t.isdigit():
                pend = int(t)
            elif pend is not None:
                ans[pend] = t
                pend = None
        if len(ans) >= min_n:
            return ('B', ans, {})
    # C：横排 1.B 2.C
    ans = {}
    for m in C.finditer(reg):
        no = int(m.group(1))
        if no not in ans:
            ans[no] = m.group(2).replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D')
    if len(ans) >= min_n:
        return ('C', ans, {})
    # F：区间罗列 1-5 CCDBA
    ans = {}
    for m in re.finditer(r'(?<!\d)(\d{1,2})\s*[-–—~至]\s*(\d{1,2})\s*[:：]?\s*([A-DＡ-Ｄ√×]{2,})', reg):
        a, b = int(m.group(1)), int(m.group(2))
        s = m.group(3).replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D')
        if 0 < b - a + 1 <= 40 and len(s) in (b - a + 1, b - a + 1 + 1):
            for k, ch in enumerate(s):
                if a + k <= b:
                    ans.setdefault(a + k, ch)
    if len(ans) >= min_n:
        return ('F', ans, {})
    # G：单字母行 30. D
    for m in re.finditer(r'(?m)^\s*(\d{1,2})\s*[．.、]\s*([A-DＡ-Ｄ√×])\s*$', reg):
        ans.setdefault(int(m.group(1)), m.group(2).replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D'))
    if len(ans) >= min_n:
        return ('G', ans, {})
    # H：答案版（题干后跟【解答】），只取「故答案为：」这种确定答案
    marks = list(re.finditer(r'(?m)^\s*(\d{1,2})\s*[．.、]', reg))
    ans = {}
    for k, m in enumerate(marks):
        end = marks[k + 1].start() if k + 1 < len(marks) else len(reg)
        seg = reg[m.end():end]
        if '【解答】' not in seg and '【分析】' not in seg:
            continue
        g = re.search(r'故答案为?[:：]\s*([^\n]{1,300})', seg)
        if g:
            ans[int(m.group(1))] = g.group(1).strip()
    if len(ans) >= 3:
        return ('H', ans, {})
    return ('识别失败', {}, {})

