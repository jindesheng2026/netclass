# -*- coding: utf-8 -*-
import csv, os, sqlite3, json
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['桶']=='B08']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for r in rows[:6]:
    d=con.execute("SELECT stem,options,answer FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    print(f"\n#{r['题目id']} ans={d['answer']}")
    print(' 题干:',(d['stem'] or '')[:70])
    try:
        opts=json.loads(d['options'] or '[]')
        print(' 选项:',[o[:18] for o in opts])
    except Exception as e:
        print(' 选项解析失败',e)
con.close()
