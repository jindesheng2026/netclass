# -*- coding: utf-8 -*-
"""计算1000题：用算式本身验算题目/答案配对是否正确。
题干算一遍、答案的最终值算一遍，不相等就拎出来人工看。
用法：python tools/verify_calc1000.py
"""
import os
import re
import csv
import sys
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

SUPMAP = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4',
          '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9'}


def norm(s):
    s = s.replace('×', '*').replace('−', '-').replace('—', '-')
    s = s.replace('（', '(').replace('）', ')')
    # 连续上标要一起转（²⁰¹¹ 是 2011 次方，不能拆成 **2**0**1**1）
    s = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**' + ''.join(SUPMAP[c] for c in m.group(0)), s)
    s = re.sub(r'\|([^|]+)\|', r'abs(\1)', s)   # 绝对值
    # 带分数：-3 8/9 → -(3+8/9)；3 8/9 → (3+8/9)
    s = re.sub(r'(?<![\d).])-\s*(\d+)\s+(\d+)\s*/\s*(\d+)', r'-(\1+\2/\3)', s)
    s = re.sub(r'(\d+)\s+(\d+)\s*/\s*(\d+)', r'(\1+\2/\3)', s)
    # 分式是整体：先把 ÷ 藏起来，免得 a÷b/c 被吃成 (a÷b)/c
    s = s.replace('÷', '#')
    s = re.sub(r'(?<![\d)(])(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)', r'(\1/\2)', s)
    s = s.replace('#', '/')
    s = s.replace('[', '(').replace(']', ')')
    return s


def calc(expr):
    e = norm(expr).replace(' ', '')
    if not e or not re.fullmatch(r'[\d+\-*/().abs]+', e):
        raise ValueError('含非法字符')
    if 'abs' in e and re.search(r'(?<!a)(?<!ab)bs', e.replace('abs', '')):
        raise ValueError('可疑函数')
    return float(eval(e, {'__builtins__': {}}, {'abs': abs}))


def final_value(ans):
    parts = [p for p in ans.split('=') if p.strip()]
    if not parts:
        return None
    for p in reversed(parts):
        try:
            return calc(p)
        except Exception:
            continue
    return None


def main():
    rows = list(csv.DictReader(open('data/计算1000题_配对.csv', encoding='utf-8-sig')))
    ok, bad, skip = [], [], []
    for r in rows:
        stem = (r['stem'] or '').strip()
        ans = (r['answer'] or '').strip()
        try:
            v1 = calc(stem)
        except Exception as e:
            skip.append((r['seq'], stem, ans, '题干算不了: %s' % e))
            continue
        try:
            v2 = final_value(ans)
        except Exception as e:
            v2 = None
        if v2 is None:
            skip.append((r['seq'], stem, ans, '答案没数值'))
            continue
        if abs(v1 - v2) <= max(1e-6, abs(v2) * 1e-9):
            ok.append(r['seq'])
        else:
            bad.append((r['seq'], stem, ans, '题=%.6g 答=%.6g' % (v1, v2)))

    print('总 %d 题：验算通过 %d，不一致 %d，无法验算 %d' % (len(rows), len(ok), len(bad), len(skip)))
    if bad:
        print('\n== 不一致（前 20）==')
        for b in bad[:20]:
            print('  %s. %s' % (b[0], b[1][:70]))
            print('      答案: %s   %s' % (b[2][:60], b[3]))
    if skip:
        print('\n== 无法验算（前 15）==')
        for s in skip[:15]:
            print('  %s. %s' % (s[0], s[1][:70]))
            print('      答案: %s  (%s)' % (s[2][:50], s[3]))


if __name__ == '__main__':
    main()
