# -*- coding: utf-8 -*-
"""D436 判据定稿（窄）：
S1 虚词洞（公式层整段缺失）：数学虚词 + 空格 + 单字虚词，>=2 处，排除表格
S2 下标炸行：单字母后 空格1 空格2，排除表格
S3 错因点评句：含「解法错误」强短语，无填空线/问号，长<=130
S4 答案碎片：fill 答案 1-3 小写字母 + 题干分数求值断口
另加强制名单（用户报题中判据抓不到的）
"""
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

S1 = re.compile(r'(设|已知|若|对于|方程|函数|式|表达式|代数式)\s{1,3}(是|的|为|有|与)')
S2 = re.compile(r'[a-zA-Z]\s{1,3}1\s{1,3}2(?![0-9０-９])')
S3P = re.compile(r'直接保留错解|直接漏解|方程列错|全部无效|直接漏掉|直接删除|直接舍去|也要舍去|不取舍|直接保留')
S4H = re.compile(r'[+*/]\s{1,3}(的值为|的值是)|x\s{1,3}x')
TAB = re.compile(r'[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]')
FORCE = {1918715: 'S5 上下标混写(x1 与 x² 同题，且 2x x1 2 断行)'}

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1""").fetchall()
plan = []
cnt = {}
for id_, rid, qt, st, an, nm in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    rs = []
    tbl = ('表' in flat) or bool(TAB.search(s))
    if len(S1.findall(s)) >= 2 and not tbl:
        rs.append('S1 虚词洞')
    if S2.search(s) and not tbl:
        rs.append('S2 下标炸行')
    if (len(flat) <= 130 and '_' not in s and '＿' not in s and '？' not in flat and '?' not in flat
            and S3P.search(flat)):
        rs.append('S3 错因点评句')
    a = re.sub(r'\s+', '', an or '')
    if qt == 'fill' and 0 < len(a) <= 3 and a.isalpha() and a.islower() and S4H.search(s):
        rs.append('S4 答案碎片')
    if id_ in FORCE:
        rs.append(FORCE[id_])
    if rs:
        plan.append({'id': id_, 'rid': rid, 'qtype': qt, 'stem': s[:200], 'ans': a, 'res': nm, 'reasons': rs})
        for r in rs:
            k = r.split(' ')[0]
            cnt[k] = cnt.get(k, 0) + 1
print('在池 %d ｜ 命中 %d' % (len(rows), len(plan)))
for k, v in sorted(cnt.items()):
    print('  %s: %d' % (k, v))
print('\nS3 全部：')
for p in plan:
    if any('S3' in r for r in p['reasons']):
        print('  #%-8d rid=%-6d | %s' % (p['id'], p['rid'], re.sub(r'\s+', ' ', p['stem'])[:100]))
REP = [1912283, 1931523, 1912894, 1913027, 1918715]
print('\n报题覆盖：')
for qid in REP:
    f = [p for p in plan if p['id'] == qid]
    print('  #%-8d %s' % (qid, '/'.join(f[0]['reasons']) if f else '未命中！'))
json.dump(plan, open(os.path.join(EXP, '_d436_plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
