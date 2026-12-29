# -*- coding: utf-8 -*-
"""D436 精确扫描（只读，出抽样供人工核对误伤）
H1 虚词洞  ：数学虚词后紧跟空格再接单字虚词（设 是 / 方程 的 / 则 的）
H2 下标炸行：单个字母后跟空格 1 空格 2（y 1 2 / x 1 2）
H3 点评句  ：无填空线、无问号、以「直接…错解/漏解/列错/无效」收尾的错误原因点评
"""
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

H1 = re.compile(r'(设|已知|若|对于|方程|函数|式|表达式|代数式)\s{1,3}(是|的|为|有|与)')
H2 = re.compile(r'[a-zA-Z]\s{1,3}1\s{1,3}2(?![0-9０-９])')
H3TAIL = re.compile(r'(直接保留|直接漏解|直接漏掉|列错|全部无效|不取舍|写错位|出错的步骤|直接删除|直接舍去|默认全程|直接相乘)')

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1""").fetchall()
out = {'H1': [], 'H2': [], 'H3': []}
for id_, rid, qt, st, an, ana, nm in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    h1 = len(H1.findall(s)) >= 1
    h2 = bool(H2.search(s))
    h3 = (len(flat) <= 130 and ('_' not in s and '＿' not in s)
          and ('？' not in flat and '?' not in flat) and H3TAIL.search(flat) and qt in ('solve', 'fill'))
    if h1:
        out['H1'].append([id_, rid, qt, s[:160], (an or '')[:20], nm])
    if h2:
        out['H2'].append([id_, rid, qt, s[:160], (an or '')[:20], nm])
    if h3:
        out['H3'].append([id_, rid, qt, s[:160], (an or '')[:20], nm])
print('在池 %d' % len(rows))
for k in ('H1', 'H2', 'H3'):
    print('%s: %d' % (k, len(out[k])))
json.dump(out, open(os.path.join(EXP, '_d436_hits.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

import random
random.seed(20261215)
for k in ('H1', 'H2', 'H3'):
    arr = out[k]
    print('\n===== %s 抽样 %d / %d' % (k, min(14, len(arr)), len(arr)))
    pick = arr if len(arr) <= 14 else random.sample(arr, 14)
    for x in pick:
        print('  #%-8s %-5s | %s' % (x[0], x[2], re.sub(r'\s+', ' ', x[3])[:110]))
