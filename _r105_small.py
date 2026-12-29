# -*- coding: utf-8 -*-
"""导出 B05/B09/B13 全量在池原文（小桶），供逐题核对。"""
import sqlite3, os, csv, datetime
ROOT = r'E:\jin\netclass'; DB = os.path.join(ROOT,'data','app.db')
EXP = os.path.join(ROOT,'data','export'); TODAY = datetime.date.today().strftime('%Y%m%d')
DET = os.path.join(EXP, f'_r105_G7病害明细_{TODAY}.csv')
want = {'B05_页脚卷名','B09_选项内嵌字母','B13_题干串下一大题'}
rows=[]
with open(DET, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['在池']=='是' and r['桶码'] in want: rows.append(r)
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
out=os.path.join(EXP,f'_r105_P1小桶复核_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['桶码','id','rid','seq','题型','题干','选项','答案'])
    for r in rows:
        q=c.execute("SELECT stem,options,answer FROM questions WHERE id=?",(int(r['题目id']),)).fetchone()
        w.writerow([r['桶码'],r['题目id'],r['资源id'],r['seq'],r['题型'],
                    (q['stem'] or '').replace('\n',' ⏎ '),
                    (q['options'] or '').replace('\n',' ⏎ '),
                    (q['answer'] or '').replace('\n',' ⏎ ')])
c.close(); print('rows',len(rows),'->',out)
