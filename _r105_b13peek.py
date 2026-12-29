# -*- coding: utf-8 -*-
import csv, os, sqlite3, re
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_在池病害总台账_新口径_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for b in ['B13_题干串下一大题','B20_悬空结尾','B09_选项内嵌字母']:
    rs=[r for r in rows if r['桶码']==b]
    print('\n======',b,' 共',len(rs))
    for r in rs[:8]:
        d=con.execute("SELECT stem,options,answer,analysis FROM questions WHERE id=?",(r['题目id'],)).fetchone()
        print(f" #{r['题目id']} {r['年级']} ans={d['answer']} 题干={re.sub(r'\s+',' ',d['stem'] or '')[:55]}")
con.close()
