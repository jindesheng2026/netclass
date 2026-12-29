# -*- coding: utf-8 -*-
"""P3 候选：drop 桶在池题回库取现状，供核对是否真残题。"""
import sqlite3, os, csv, datetime
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
DROP={'B01_空题干','B02_答案等于题干','B18_题干元信息残题','B19_纯数字乱码'}
cand={}
for r in csv.DictReader(open(DET,encoding='utf-8-sig')):
    if r['在池']=='是' and r['桶码'] in DROP:
        cand.setdefault(int(r['题目id']), r['桶码'])
print('drop 在池候选', len(cand))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
out=os.path.join(EXP,f'_r105_P3出池候选_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','rid','seq','qtype','桶码','has_answer','pickable','is_final','题干','选项','答案'])
    for qid,b in sorted(cand.items()):
        row=cur.execute("SELECT resource_id,seq,qtype,stem,options,answer,has_answer,pickable,is_final FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        w.writerow([qid,row['resource_id'],row['seq'],row['qtype'],b,row['has_answer'],row['pickable'],row['is_final'],
                    (row['stem'] or '').replace('\n',' ⏎ '),(row['options'] or '').replace('\n',' ⏎ '),(row['answer'] or '').replace('\n',' ⏎ ')])
con.close(); print(out)
