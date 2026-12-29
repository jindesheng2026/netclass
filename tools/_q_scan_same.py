# -*- coding: utf-8 -*-
"""三题报错的全库同类扫描：答案混解析 / 上标碎片 / 解析重复"""
import sqlite3, re, json
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row

print('== A 答案混解析（答案过长且带推理词） ==')
sql = ("SELECT COUNT(*) FROM questions WHERE has_answer=1 AND LENGTH(answer)>50 AND "
       "(answer LIKE '%故答案%' OR answer LIKE '%解析%' OR answer LIKE '%解：%' OR "
       "answer LIKE '%根据%' OR answer LIKE '%本题%')")
nA = c.execute(sql).fetchone()[0]
print('  %d 题' % nA)
for r in c.execute(sql.replace('COUNT(*)', 'id, resource_id, qtype, answer') + ' LIMIT 5'):
    print('  #%d rid=%d %s | %s' % (r['id'], r['resource_id'], r['qtype'], (r['answer'] or '')[:70]))

print('\n== B 题干上标/分数碎片（连续单数字空格行） ==')
FRAG = re.compile(r'(?:^|\n)\s*1(?: 1){3,}\s*(?:\n|$)')
rows = c.execute("SELECT id, resource_id, stem FROM questions WHERE stem LIKE '%1 1 1%'").fetchall()
nB = 0
hit = []
for r in rows:
    if FRAG.search(r['stem'] or ''):
        nB += 1
        if len(hit) < 5:
            hit.append(r)
print('  疑似 %d 题（含 1 1 1 片段的共 %d 题）' % (nB, len(rows)))
for r in hit:
    print('  #%d rid=%d %s' % (r['id'], r['resource_id'], (r['stem'] or '')[:80].replace('\n', ' / ')))

print('\n== C 解析首句重复 ==')
sqlC = ("SELECT COUNT(*) FROM questions WHERE LENGTH(analysis)>20 AND "
        "SUBSTR(analysis,1,20) = SUBSTR(analysis, INSTR(SUBSTR(analysis,21), SUBSTR(analysis,1,20))+20, 20)")
print('  粗筛 %d 题' % c.execute(sqlC).fetchone()[0])

print('\n== D 题干字母数字紧排（aⁿb³ 丢上标） ==')
PAT = re.compile(r'[a-z]\d{1,3}[a-z]\d')
rowsD = c.execute("SELECT id, resource_id, stem, answer FROM questions WHERE stem LIKE '%单项式%' AND qtype='fill'").fetchall()
nD = sum(1 for r in rowsD if PAT.search(r['stem'] or ''))
print('  单项式类 fill 题 %d，其中疑似上标丢失 %d' % (len(rowsD), nD))
for r in rowsD[:4]:
    print('  #%d %s' % (r['id'], (r['stem'] or '')[:80].replace('\n', ' ')))
