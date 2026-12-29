# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, struct, hashlib
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
rows=[]
with open(r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(r)
IMG_RE=__import__('re').compile(r'【IMG:([^】]+)】')
targets=[1616971,1616994,2093470,2101206,2101940,2102960,2103022,2104083,2104555,2120119,2120446,2121281,2121300]
for qid in targets:
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*100)
    print(f'#{qid} rid={q["resource_id"]} qt={q["qtype"]} ha={q["has_answer"]} kp={q["kp"]}')
    print('STEM:',(q['stem'] or '')[:300])
    print('OPTIONS:',(q['options'] or '')[:300])
    print('ANSWER:',(q['answer'] or '')[:120])
    print('ANALYSIS:',(q['analysis'] or '')[:160])
db.close()
