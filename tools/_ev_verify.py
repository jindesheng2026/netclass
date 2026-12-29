# -*- coding: utf-8 -*-
"""核验本轮修好的卷：题数 / pickable / 答案 / 是否仍被 pool_block 挡着。"""
import csv
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db

rows = [r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'export', '_failed_ev.csv'),
                                     encoding='utf-8-sig')) if r['结论'] == '修好']
print('本轮修好 %d 卷：' % len(rows))
bad = 0
for r in rows:
    rid = int(r['rid'])
    st = db.q1("SELECT parse_status,question_count,answer_count FROM resources WHERE id=?", (rid,))
    pk = db.q1("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1", (rid,))['c']
    blk = db.q1("SELECT COUNT(*) c FROM pool_block WHERE rid=? AND active=1", (rid,))['c']
    flag = ''
    if pk == 0 or blk:
        flag = '  <== 题不进池'
        bad += 1
    print('  %6d %-38s %s %s题 答案%s 可抽%s 闸%s%s' % (
        rid, r['名称'][:36], st['parse_status'], st['question_count'], st['answer_count'], pk, blk, flag))
print('\n有问题 %d 卷' % bad)

print('\n=== 抽查 734015 的题 ===')
for q in db.qall("SELECT seq,qtype,stem,options,answer,has_answer,pickable FROM questions WHERE resource_id=734015 ORDER BY seq LIMIT 3"):
    print('seq=%s %s ans=%r pickable=%s' % (q['seq'], q['qtype'], (q['answer'] or '')[:30], q['pickable']))
    print('  题面:', re.sub(r'【IMG:[^】]*】', '[图]', q['stem'])[:200].replace('\n', ' '))
    print('  选项:', [re.sub(r'【IMG:[^】]*】', '[图]', o)[:30] for o in __import__('json').loads(q['options'] or '[]')])
