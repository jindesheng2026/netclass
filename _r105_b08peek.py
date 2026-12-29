# -*- coding: utf-8 -*-
import csv, os, sqlite3, re, json, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_在池病害总台账_新口径_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
def peek(bucket, gbl, n=10):
    ids=[r['题目id'] for r in rows if r['桶码']==bucket and r['年级']==gbl][:n]
    print(f'\n===== {gbl} {bucket} 样例 =====')
    for q in ids:
        r=con.execute("SELECT id,qtype,options,answer,stem FROM questions WHERE id=?",(q,)).fetchone()
        if not r: continue
        try: arr=json.loads(r['options']) if r['options'] else []
        except Exception: arr=[]
        print(f"\n#{q} {r['qtype']} ans={r['answer']}")
        for i,x in enumerate(arr): print(f"   {chr(65+i)}. {x}")
peek('B08_选项重复','七年级',8)
con.close()
