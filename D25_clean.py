# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, random
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D25\D25_分层.csv',encoding='utf-8-sig')))
PAGE=re.compile(r'分层练习|解析版|学生版|教师版|^\s*页\s|\d\s*/\s*\d+\s*页|【知识点】|【点睛】|【分析】|【点评】|【详解】|不唯一|分别代入|验证即可|代入关系式')
FRAG=re.compile(r'[（(]\d[）)]\s*[²³]?\s*(?:\n|$|或|．|\.)|[³²]\s*$')
clean=[r['qid'] for r in rows if r['cat']=='LONG_在位候选' and not PAGE.search(r['ans']) and not FRAG.search(r['ans'])]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
random.seed(11)
for q in random.sample(clean,20):
    d=db.execute("SELECT stem,answer,analysis,images,qtype FROM questions WHERE id=?",(int(q),)).fetchone()
    print("="*70)
    print(f"#{q} {d[4]} ans_len={len(d[1].strip())} imgs={len(d[3] or [])} ana={len((d[2] or '').strip())}")
    print(" STEM:",(d[0] or '')[:58].replace('\n','|'))
    print(" ANS :",repr(d[1])[:150])
db.close()
