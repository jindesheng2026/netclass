# -*- coding: utf-8 -*-
u"""表格式答案抽取：答案卷里「题号一行 + 答案一行」的形态（1 | 2 | 3 ... / A | B | C ...）

初中数学参考答案卷高频形态：
    一、选择题
    1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10
    A | C | B | D | A | B | C | A | D | B
或空格分隔：1 2 3 4 5 … / A C B D A …
"""
import re
NUMROW = re.compile(u'^\\s*(\\d{1,2})((?:\\s*(?:[|｜]|,|，|、)\\s*|\\s{1,6})\\d{1,2})+\\s*$')
LETROW = re.compile(u'^\\s*([A-DＡ-Ｄ])((?:\\s*(?:[|｜]|,|，|、)\\s*|\\s{1,6})[A-DＡ-Ｄ])+\\s*$')
SEP = re.compile(u'[|｜,，、]|\\s{1,6}')


def toks(s):
    s = s.strip()
    nums = re.findall(u'\\d{1,2}', s)
    lets = re.findall(u'[A-DＡ-Ｄ]', s)
    return nums, lets


def table_answers(lines, max_gap=3):
    """返回 [(起行, {题号: 答案})]，同页/相邻两行构成一组"""
    out = []
    used = set()
    n = len(lines)
    for i in range(n):
        if i in used:
            continue
        if not NUMROW.match(lines[i] or u''):
            continue
        nums, _ = toks(lines[i])
        if len(nums) < 3:
            continue
        # 答案行在下面 1..max_gap 行内
        for j in range(i + 1, min(n, i + 1 + max_gap)):
            if not LETROW.match(lines[j] or u''):
                continue
            _, lets = toks(lines[j])
            if len(lets) != len(nums):
                continue
            m = {}
            ok = True
            for k, v in zip(nums, lets):
                nv = int(k)
                if nv in m:
                    ok = False
                    break
                m[nv] = {u'Ａ': u'A', u'Ｂ': u'B', u'Ｃ': u'C', u'Ｄ': u'D'}.get(v, v)
            if ok and len(m) >= 3:
                out.append((i, m))
                used.add(i); used.add(j)
                break
    return out
