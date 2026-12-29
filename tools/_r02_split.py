# -*- coding: utf-8 -*-
"""R02 分流：判据内 2,218 题按「可修/该换题型/该出池/该重解析」分类，dry run"""
import sqlite3, re
from collections import Counter

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

MARK = re.compile(u'【知识点】|【分析】|【解答】|【解析】|【详解】|【答案】|【点睛】|【考点】|【难度】|【专题】')
FOOT = re.compile(u'(?:^|\\n)\\s*(?:页|评卷人|得\\s*分|第\\s*\\d+\\s*页|共\\s*\\d+\\s*页)\\s*(?:$|\\n)|'
                  u'（解析版）|（学生版）|（含答案）')
CONCL = re.compile(u'答：|故答案为|故填|答案为|所以.{0,30}(?:是|为|=)')
SOLVE_HEAD = re.compile(u'^\\s*解：|^\\s*分析：|^\\s*解析：|根据题意|由题意')
OPTISH = re.compile(u'\\b[A-D][．.、]')

rows = c.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions "
                 "WHERE qtype IN ('fill','choice','judge') AND has_answer=1 AND LENGTH(answer)>18").fetchall()
LONG = re.compile(u'故答案为|解：|答：|解析|根据|本题')
hit = [r for r in rows if LONG.search(r['answer'] or '')]
print('R02 判据内 %d 题' % len(hit))

cat = Counter()
samples = {}
def add(k, r, why=''):
    cat[k] += 1
    samples.setdefault(k, []).append('#%d %s len=%d %s %s' % (r['id'], r['qtype'], len(r['answer']),
                                                             (r['answer'] or '').replace('\n', ' ⏎ ')[:66], why))

for r in hit:
    a = (r['answer'] or '').strip()
    if OPTISH.search(a) and r['qtype'] != 'choice':
        add('D_选项串进答案', r); continue
    if MARK.search(a) or FOOT.search(a):
        add('A_尾部标签残留', r); continue
    if CONCL.search(a):
        add('B_其实有结论（该改solve）', r); continue
    if SOLVE_HEAD.search(a):
        add('C_纯推理无结论（该出池）', r); continue
    add('E_其他', r)

for k, v in cat.most_common():
    print('\n%-26s %d' % (k, v))
    for s in samples[k][:4]:
        print('   ' + s)
c.close()
