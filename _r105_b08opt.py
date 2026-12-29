# -*- coding: utf-8 -*-
import csv, os, sqlite3, json, collections
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['桶']=='B08']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db')
stat=collections.Counter(); detail=[]
for r in rows:
    qid=r['题目id']
    opt=con.execute("SELECT options FROM questions WHERE id=?",(qid,)).fetchone()[0]
    try: opts=json.loads(opt or '[]')
    except: opts=[]
    n=len(opts); uniq=len(set(o.strip() for o in opts))
    if n<3: stat['选项<3']+=1
    elif uniq<=1: stat['选项全同碎片']+=1
    elif uniq<=2: stat['选项近同']+=1
    else: stat['选项尚可']+=1
    detail.append((qid,n,uniq))
print('B08 选项分布',dict(stat))
con.close()
