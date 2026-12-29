# -*- coding: utf-8 -*-
import sqlite3, os, csv, datetime, collections
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); TODAY='20261216'
con=sqlite3.connect(os.path.join(ROOT,'data','app.db'))
tot=con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
ob=con.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
pk=con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
bak=con.execute("SELECT COUNT(DISTINCT id) FROM _r99_bak").fetchone()[0]
print(f'total={tot} opts_bad={ob} pickable={pk} bak_id={bak}')
print('--- bak 分批 ---')
for ts,n in con.execute("SELECT ts,COUNT(*) FROM _r99_bak GROUP BY ts ORDER BY ts"):
    print(ts,n)
# 在池清单
p=os.path.join(EXP,f'_r105_全学科在池病害清单_{TODAY}.csv')
if os.path.exists(p):
    rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
    print('--- 在池清单',len(rows),'---')
    print('动作',dict(collections.Counter(r['动作'] for r in rows)))
    print('学科',dict(collections.Counter(r['学科'] for r in rows)))
    print('桶',dict(collections.Counter(r['桶码'] for r in rows)))
con.close()
