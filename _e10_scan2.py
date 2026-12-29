# -*- coding: utf-8 -*-
"""收窄判据：只取「明确不可能」的答案错配，逐条给出证据（只读）"""
import re
import sqlite3
import sys

sys.path.insert(0, '.')
import config

c = sqlite3.connect(config.DB_PATH, timeout=30)
c.execute('PRAGMA busy_timeout=900000')
TOT = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]

SYM = re.compile(r'^[√×✓✗对错]{1,3}$')
BARE = re.compile(r'^\d{1,4}(\s+\d{1,4}){2,}$')
ASK = re.compile(r'(多少|几[个只人元米千克时天分秒]|求[^解]|怎样|如何|为什么)')

rows = c.execute("SELECT id,resource_id,seq,qtype,stem,answer FROM questions "
                 "WHERE has_answer=1 AND answer<>''").fetchall()

# 类 1：对错符号，但题型不是 judge，且题干不是判断式（末尾没有（）且没有“判断”）
c1 = []
for qid, rid, seq, qtype, stem, ans in rows:
    a, s = (ans or '').strip(), (stem or '')
    if not SYM.match(a):
        continue
    if qtype == 'judge':
        continue
    tail = s.strip()[-6:]
    if '（）' in tail or '()' in tail or '判断' in s[:20]:
        continue
    c1.append((qid, rid, seq, qtype, s, a))

# 类 2：3 个以上裸数字答案，题干有明确设问且是解答题
c2 = []
for qid, rid, seq, qtype, stem, ans in rows:
    a, s = (ans or '').strip(), (stem or '')
    if not BARE.match(a):
        continue
    if qtype == 'fill' and ('（）' in s or '()' in s):
        continue
    if not ASK.search(s):
        continue
    c2.append((qid, rid, seq, qtype, s, a))

for name, lst in (('类1 对错符号错挂', c1), ('类2 多裸数错挂', c2)):
    print('\n== %s：%d 条（占全库 %.3f%%）' % (name, len(lst), 100.0 * len(lst) / TOT))
    for qid, rid, seq, qtype, s, a in lst[:12]:
        print('  #%s 卷%s seq%s [%s] 答案=%s' % (qid, rid, seq, qtype, repr(a)[:34]))
        print('     %s' % s[:78].replace('\n', ' '))
    vol = len({x[1] for x in lst})
    print('  涉及卷数：%d' % vol)

c.close()
import json
json.dump({'c1': [[x[0], x[1], x[2], x[4][:120], x[5]] for x in c1],
           'c2': [[x[0], x[1], x[2], x[4][:120], x[5]] for x in c2]},
          open(r'data\export\答案错配_20261215.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n明细已写 data\\export\\答案错配_20261215.json')
