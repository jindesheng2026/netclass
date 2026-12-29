# -*- coding: utf-8 -*-
r"""fix_ans_stem.py —— 答案字段等于题干（没有真答案）

判据（严格）：都去掉【IMG】标记、开头的来源括注、所有空白后，
answer 与 stem 完全相同。这类题的 has_answer=1 是假的，出池。
不同时处理「答案=题干+算式」的正例（那是正常的）。
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\答案等于题干_20261205.csv'
APPLY = '--apply' in sys.argv

WS = re.compile(r'[\s\u3000]+')
IMG = re.compile(r'【IMG:([^】]*)】')
SRC = re.compile(r'^[（(][^）)]{4,40}[）)]')


def imgs(x):
    return set(IMG.findall(x or ''))


def norm(x):
    x = IMG.sub('', x or '')
    x = SRC.sub('', x)
    return WS.sub('', x)


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,r.subject "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1 and q.has_answer=1 and length(q.answer)>8").fetchall()
hit, skip_img = [], 0
for r in rows:
    a, s = norm(r['answer']), norm(r['stem'])
    if not a or not s or a != s:
        continue
    ia, is_ = imgs(r['answer']), imgs(r['stem'])
    if ia and ia != is_:
        skip_img += 1        # 答案是另一张图（作图题），正常
        continue
    hit.append(r)

print('答案=题干（纯文字相同、答案无独立配图）%d 题 / %d 卷' % (len(hit), len(set(r['resource_id'] for r in hit))))
print('排除作图题（答案自带不同配图）%d 题' % skip_img)
from collections import Counter
print(Counter(r['subject'] for r in hit).most_common())
for r in hit[:8]:
    print('  #%d 卷%d %s | %r' % (r['id'], r['resource_id'], r['subject'], (r['answer'] or '')[:55].replace('\n', ' ')))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '科目', '题型', '题干', '答案'])
    for r in hit:
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], r['qtype'],
                    (r['stem'] or '')[:200], (r['answer'] or '')[:120]])
print('清单 ->', OUT)

if not APPLY:
    print('dry-run。加 --apply 执行。')
    c.close(); sys.exit()
for r in hit:
    c.execute('update questions set pickable=0 where id=?', (r['id'],))
c.commit()
print('已出池 %d 题' % len(hit))
c.close()
