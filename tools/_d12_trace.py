# -*- coding: utf-8 -*-
"""边界日志演示：3 卷走 parse_lines + trace，并核对 trace 前后题数一致"""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
os.environ.setdefault('PARSER_TRACE', os.path.join(BASE, 'data', 'export', '_trace'))
import parser, parselog

CTX = os.path.join(BASE, 'data', 'export', '_d11_ctx')
DEMO = [('6430', '答案册(文末集中)'), ('6113', '教师版(题后带答案/解析)'), ('7781', '学生版(无答案)')]

for rid, tag in DEMO:
    p = os.path.join(CTX, '%s.txt' % rid)
    if not os.path.exists(p):
        print('缺缓存', rid)
        continue
    lines = open(p, encoding='utf-8').read().split('\n')
    a = parser.parse_lines(list(lines), keep_num=True)
    tr = parselog.Trace(int(rid), 'demo-%s' % rid, p)
    b = parser.parse_lines(list(lines), keep_num=True, trace=tr)
    na = sum(1 for q in a if q.get('has_answer'))
    nb = len(b)
    nab = sum(1 for q in b if q.get('has_answer'))
    print('\nrid=%s 结构标签=%s' % (rid, tag))
    print('  无日志 %d 题/%d 答案   带日志 %d 题/%d 答案   一致=%s'
          % (len(a), na, nb, nab, (len(a) == nb and na == nab)))
    print('  答案区起于第 %s 行/共 %d 行，判据=%s，合并方式=%s'
          % (tr.ans.get('start_line'), tr.ans.get('total_lines'),
             tr.ans.get('by'), tr.ans.get('kind')))
    for it in tr.items[:6]:
        print('   题%-3s 行%-4s %-6s 选项%d 答案%s 解析%s %d行 依据=%s'
              % (it['num'], it['start_line'], it['qtype'], it['nopt'],
                 'Y' if it['has_ans'] else 'N', 'Y' if it['has_ana'] else 'N',
                 it['nlines'], it['by']))
    if len(tr.items) > 6:
        print('   … 共 %d 题' % len(tr.items))
    if tr.drops:
        print('  丢弃 %d 段：' % len(tr.drops))
        for d in tr.drops[:5]:
            print('    [%s] %s' % (d['why'], d['text'][:56]))
