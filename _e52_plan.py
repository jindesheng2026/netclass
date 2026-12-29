# -*- coding: utf-8 -*-
"""D436 判据定型：四类信号合一，逐题给命中理由（只读）
S1 虚词洞：数学虚词后空格接单字虚词，>=2 处
S2 下标炸行：单字母后跟 空格 1 空格 2，排除表格（含「表」或 4 连数字）
S3 点评句：无问号/填空线、长<=120、以「。」结尾、含错误原因点评词
S4 答案碎片：fill 且 answer 为 1-3 个小写字母，且题干是分数/求值结构（含「+ 的值为」或「x x」断口或 `1 2` 断行）
"""
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

S1 = re.compile(r'(设|已知|若|对于|方程|函数|式|表达式|代数式)\s{1,3}(是|的|为|有|与)')
S2 = re.compile(r'[a-zA-Z]\s{1,3}1\s{1,3}2(?![0-9０-９])')
S3W = re.compile(r'忽略|必须|不能|不要|一律|默认|导致|漏解|错解|无效|写错|列错|舍去|删除|杜绝|切忌|切记|务必|不取舍|直接')
S3NO = re.compile(r'请|求|填写|写出|说明|证明|画|计算|判断|选择|填空|解：|解方程|解答')
S4HINT = re.compile(r'[+*/]\s{1,3}(的值为|的值是)|x\s{1,3}x|[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]')

con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1""").fetchall()
plan = []
byreason = {}
for id_, rid, qt, st, an, nm in rows:
    s = st or ''
    flat = re.sub(r'\s+', '', s)
    rs = []
    if len(S1.findall(s)) >= 2 and '表' not in flat and not re.search(r'[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]', s):
        rs.append('S1 虚词洞')
    if S2.search(s) and '表' not in flat and not re.search(r'[0-9]\s{1,3}[0-9]\s{1,3}[0-9]\s{1,3}[0-9]', s):
        rs.append('S2 下标炸行')
    if (len(flat) <= 120 and '_' not in s and '＿' not in s and '？' not in flat and '?' not in flat
            and '。' in flat and S3W.search(flat) and not S3NO.search(flat[:24])):
        rs.append('S3 点评句')
    a = re.sub(r'\s+', '', an or '')
    if qt == 'fill' and 0 < len(a) <= 3 and a.isalpha() and a.islower() and S4HINT.search(s):
        rs.append('S4 答案碎片')
    if rs:
        plan.append([id_, rid, qt, s[:200], a, nm, rs])
        for r in rs:
            byreason[r] = byreason.get(r, 0) + 1

print('在池 %d ｜ 命中 %d' % (len(rows), len(plan)))
for k, v in sorted(byreason.items()):
    print('  %s: %d' % (k, v))
REP = [1912283, 1931523, 1912894, 1913027, 1918715]
print('\n用户报的 5 题是否命中：')
for qid in REP:
    f = [p for p in plan if p[0] == qid]
    print('  #%-8d %s' % (qid, f[0][6] if f else '未命中！'))
json.dump(plan, open(os.path.join(EXP, '_d436_plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

import random
random.seed(11)
print('\n抽样 18：')
for x in random.sample(plan, min(18, len(plan))):
    print('  #%-8s %-5s %s | %s' % (x[0], x[2], '/'.join(x[6]), re.sub(r'\s+', ' ', x[3])[:110]))
