# -*- coding: utf-8 -*-
"""导出 P2 待评子桶在池样本（B14/B08/B21/B20/B04），不改库。"""
import sqlite3, os, csv, datetime, re
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
det=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
want={'B14_IMG标记断头':[],'B08_选项重复':[],'B21_答案为标签无结论':[],'B20_悬空结尾':[],'B04_题干水印广告':[]}
for r in csv.DictReader(open(det,encoding='utf-8-sig')):
    if r['在池']=='是' and r['桶码'] in want:
        want[r['桶码']].append(int(r['题目id']))
for bucket,ids in want.items():
    print('\n==== %s 在池 %d ===='%(bucket,len(ids)))
    for qid in ids[:8]:
        q=con.execute("SELECT id,rid:=resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone() if False else con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        print('#%s seq%s %s'%(q['id'],q['seq'],q['qtype']))
        print('  题干:',re.sub(r'\s+',' ',q['stem'] or '')[:100])
        print('  选项:',re.sub(r'\s+',' ',q['options'] or '')[:90])
        print('  答案:',re.sub(r'\s+',' ',q['answer'] or '')[:70])
con.close()
