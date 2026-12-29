# -*- coding: utf-8 -*-
"""抽检：路由关闭答案区后丢掉的答案到底是真答案还是误抓"""
import os, sys, csv
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser
OUT = os.path.join(BASE, 'data', 'export')
CTX = {'79': os.path.join(OUT, '_d11_ctx'), '600': os.path.join(OUT, '_d11_ctx2')}
rows = list(csv.DictReader(open(os.path.join(OUT, 'D14_路由接线评估_20261210.csv'), encoding='utf-8-sig')))
pick = [r for r in rows if int(r['答案off']) > 0 and int(r['答案on']) == 0][:4]
print('答案被清零的卷 %d，抽 %d 卷看原答案：' % (
    len([r for r in rows if int(r['答案off']) > 0 and int(r['答案on']) == 0]), len(pick)))
for r in pick:
    p = os.path.join(CTX['600'], '%s.txt' % r['rid'])
    if not os.path.exists(p):
        p = os.path.join(CTX['79'], '%s.txt' % r['rid'])
    if not os.path.exists(p):
        continue
    lines = open(p, encoding='utf-8').read().split('\n')
    qs = parser.parse_lines(list(lines), keep_num=True)
    a0 = parser.detect_answer_start(lines)
    print('\nrid=%s 题%d→%d 答案%d→%d 答案区@%s/%d'
          % (r['rid'], int(r['题数off']), int(r['题数on']), int(r['答案off']), int(r['答案on']), a0, len(lines)))
    got = [(q['seq'], (q.get('answer') or '')[:56].replace('\n', ' ')) for q in qs if q.get('has_answer')]
    for seq, ans in got[:5]:
        print('   题%-3s 答案: %s' % (seq, ans))
    if a0:
        print('   答案区首 3 行: %s' % [x.strip()[:40] for x in lines[a0:a0 + 3]])
