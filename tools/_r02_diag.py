# -*- coding: utf-8 -*-
"""R02 细分：把 2,218 题拆成「能安全截尾」「应出池」「其实是别的问题」三类"""
import sqlite3, re, json
from collections import Counter

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

MARK = re.compile(u'【知识点】|【分析】|【解答】|【解析】|【详解】|【答案】|【点睛】|【考点】')
FOOT = re.compile(u'(?:^|\\n)\\s*(?:页|评卷人|得\\s*分|第\\s*\\d+\\s*页|共\\s*\\d+\\s*页)\\s*(?:$|\\n)|'
                  u'（解析版）|（学生版）|（含答案）|分层练习')
SOLVE = re.compile(u'解：|分析：|解析：|根据题意|由题意|因为.{0,40}所以|即可求解|故答案为|故选')
OPTLINE = re.compile(u'\\b[A-D][．.、]')

rows = c.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions "
                 "WHERE qtype IN ('fill','choice','judge') AND has_answer=1 AND LENGTH(answer)>18").fetchall()

cat = Counter()
detail = {k: [] for k in ('mark', 'foot', 'solve_tail', 'opt_in_ans', 'plain_long', 'multi')}

def has_multi(a):
    return len(re.findall(u'（\\d）|\\(\\d\\)', a)) >= 2 or a.count('；') >= 2

for r in rows:
    a = (r['answer'] or '').strip()
    tags = []
    if MARK.search(a):
        tags.append('mark')
    if FOOT.search(a):
        tags.append('foot')
    if SOLVE.search(a):
        tags.append('solve_tail')
    if OPTLINE.search(a) and r['qtype'] in ('fill', 'judge'):
        tags.append('opt_in_ans')
    if not tags:
        tags.append('multi' if has_multi(a) else 'plain_long')
    for t in tags:
        cat[t] += 1
        if len(detail[t]) < 4:
            detail[t].append('#%d %s len=%d %s' % (r['id'], r['qtype'], len(a), a.replace('\n', ' ⏎ ')[:70]))

print('总 %d 题' % len(rows))
for k, v in cat.most_common():
    print('%-12s %5d' % (k, v))
    for s in detail[k]:
        print('      ' + s)
c.close()
