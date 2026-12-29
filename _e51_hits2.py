# -*- coding: utf-8 -*-
"""D436 二次收紧判据（只读）
H1b：同一题里「虚词洞」>=2 处（单处多为排版空格，不算残缺）
H2b：下标炸行且排除表格（题内含「表」字或连续 4 个以上数字列）
H3b：易错点点评句 —— 无指令词（请/求/填写/解/计算/证明/判断）、无问号、无填空线、长<=120、
      且命中「直接保留错解|直接漏解|方程列错|全部无效|不取舍|直接漏掉限制」
H4 ：答案碎片 —— fill 题 answer 归一化后 ≤3 字符且全小写字母，且解析里该字母紧跟分数线上下文（a 或 b 或 c）
"""
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

H1 = re.compile(r'(设|已知|若|对于|方程|函数|式|表达式|代数式)\s{1,3}(是|的|为|有|与)')
H2 = re.compile(r'[a-zA-Z]\s{1,3}1\s{1,3}2(?![0-9０-９])')
HPICK = re.compile(r'直接保留错解|直接漏解|方程列错|全部无效|不取舍|直接漏掉限制|直接删除|直接舍去')
INSTR = re.compile(r'请|求|填写|解|计算|证明|判断|选择|填空|写出|说明|证|画')

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1""").fetchall()
hit = {'H1b': [], 'H2b': [], 'H3b': [], 'H4': []}
for id_, rid, qt, st, an, ana, nm in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    if len(H1.findall(s)) >= 2 and not (('表' in flat) or re.search(r'[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]', s)):
        hit['H1b'].append([id_, rid, qt, s[:180], (an or '')[:16], nm])
    if H2.search(s) and '表' not in flat and not re.search(r'[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]', s):
        hit['H2b'].append([id_, rid, qt, s[:180], (an or '')[:16], nm])
    if (len(flat) <= 120 and '_' not in s and '＿' not in s and '？' not in flat and '?' not in flat
            and HPICK.search(flat) and not INSTR.search(flat[:20])):
        hit['H3b'].append([id_, rid, qt, s[:180], (an or '')[:16], nm])
    a = re.sub(r'\s+', '', an or '')
    if qt == 'fill' and 0 < len(a) <= 3 and a.isalpha() and a.islower():
        hit['H4'].append([id_, rid, qt, s[:180], a, nm])

print('在池 %d' % len(rows))
for k in hit:
    print('%s: %d' % (k, len(hit[k])))
json.dump(hit, open(os.path.join(EXP, '_d436_hits2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

import random
random.seed(7)
for k in ('H1b', 'H2b', 'H4'):
    arr = hit[k]
    print('\n===== %s 抽样 %d / %d' % (k, min(16, len(arr)), len(arr)))
    pick = arr if len(arr) <= 16 else random.sample(arr, 16)
    for x in pick:
        print('  #%-8s %-5s ans=%-6s | %s' % (x[0], x[2], x[4], re.sub(r'\s+', ' ', x[3])[:120]))
print('\n===== H3b 全部 %d' % len(hit['H3b']))
for x in hit['H3b']:
    print('  #%-8s rid=%s | %s' % (x[0], x[1], re.sub(r'\s+', ' ', x[3])[:120]))
