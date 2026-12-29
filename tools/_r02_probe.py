# -*- coding: utf-8 -*-
"""R02 形态诊断：抽样打印 answer 真实内容，按可处理方式归类"""
import sqlite3, re, random

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

rows = c.execute("SELECT id,resource_id,qtype,stem,answer FROM questions "
                 "WHERE qtype IN ('fill','choice','judge') AND has_answer=1 AND LENGTH(answer)>18").fetchall()

ANS_KW = re.compile(u'故答案为|故选|正确答案是|答案：|答：')
SOLVE = re.compile(u'解：|分析：|解析：|根据题意|由题意')
SHORT = re.compile(u'^[A-H][．.、，, ]?$|^[√×对错]$')

def kind_of(a):
    a = a.strip()
    m = ANS_KW.search(a)
    s = SOLVE.search(a)
    if m:
        # 关键词前有多少字：前面大量文字说明解析在前
        return 'kw@%d' % m.start()
    if s:
        return 'solve@%d' % s.start()
    return 'none'

from collections import Counter
cnt = Counter()
print('总样本（len>18）%d 题\n' % len(rows))
random.seed(7)
sample = random.sample(rows, 40)
for r in sample:
    a = (r['answer'] or '').replace('\n', ' ⏎ ')
    cnt[kind_of(r['answer'] or '')] += 1
    print('#%d %s len=%d  %s' % (r['id'], r['qtype'], len(r['answer'] or ''), a[:78]))

print('\n形态分布（40 条抽样）：', cnt)
c.close()
