# -*- coding: utf-8 -*-
"""D39 错挂判型汇总: 人工逐条核对 80 条后的分档。只读。"""
import os, sys, sqlite3, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
# 真错挂: 概念/辨析选择题, 解析整段为他题完整解答
WRONG=[1851312,1851319,1851311,1851313,1851314,1851316,
 1857021,1860381,1901125,1901128,1946993,1947138,1947139,1961193,
 1858333,1879452,1881683,1881902,1914481,1946858,1946895,1947090,
 1950379,1950388,1951844,1952840,1960524,1960658,1964791,2228508]
# 边界: 解析主体与题干对应, 段内混入少量他题碎片, 摘出
BORDER=[2126101,1872659]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
rows=[]
for qid in WRONG:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: print(qid,'不在库'); continue
    g=con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    rows.append((qid,q['resource_id'],q['qtype'],'G' if g else '-','A' if a else '-','M' if m else '-',
                 'GUARD' if guard else 'OK',q['answer'] or '',q['stem'][:30]))
print('真错挂',len(rows),' 护栏',sum(r[7]=='GUARD' for r in rows))
for r in rows: print('  #%s rid%s %s 护栏%s%s%s %s ans=%s | %s'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6],repr(r[7]),r[8]))
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D39_mismatch_wrong.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qtype','golden','answers','manual','guard','answer','stem'])
    for r in rows: w.writerow(r)
con.close()
