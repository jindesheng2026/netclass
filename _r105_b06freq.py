# -*- coding: utf-8 -*-
"""B06 字符频率统计 + 真缺字清单导出。"""
import sqlite3, os, csv, re, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
TYPE=os.path.join(EXP,f'_r105_B06分型_{TODAY}.csv')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
freq=collections.Counter(); fffd=[]
for r in csv.DictReader(open(TYPE,encoding='utf-8-sig')):
    qid=int(r['id']); tag=r['乱码族']
    q=con.execute("SELECT resource_id,seq,qtype,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    t=(q['stem'] or '')+(q['answer'] or '')+(q['analysis'] or '')
    for ch in t:
        if ch in 'íìîï´\\uf028\\uf029Ä£ýþ�Å∗': freq[ch]+=1
    if tag=='FFFD':
        fffd.append((qid,q['resource_id'],q['seq'],q['qtype'],(q['stem'] or '')[:80].replace('\n',' ⏎ '),(q['answer'] or '')[:40].replace('\n',' ⏎ ')))
print('B06 乱码字符频率:')
for ch,n in freq.most_common(): print(f'  U+{ord(ch):04X} {ch!r}: {n}')
out=os.path.join(EXP,f'_r105_B06真缺字待回源_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','rid','seq','qtype','题干摘要','答案'])
    for x in fffd: w.writerow(x)
print('真缺字', len(fffd), '->', out)
con.close()
