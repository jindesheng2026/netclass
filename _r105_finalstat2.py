# -*- coding: utf-8 -*-
import sqlite3, os, csv, datetime, collections, glob
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(os.path.join(ROOT,'data','app.db'))
print('=== bak 分批 ts ===')
for ts,n in con.execute("SELECT ts,COUNT(*) FROM _r99_bak GROUP BY ts ORDER BY ts"):
    print(ts,n)
print('bak 去重id',con.execute("SELECT COUNT(DISTINCT id) FROM _r99_bak").fetchone()[0])
# 回源明细
for f in [f'_r105_七九九回源明细_{TODAY}.csv', f'_r105_clean未写并入回源_{TODAY}.csv']:
    p=os.path.join(EXP,f)
    if os.path.exists(p):
        rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
        print(f,'行',len(rows))
# 在池清单分学科/动作
pool=list(csv.DictReader(open(os.path.join(EXP,f'_r105_全学科在池病害清单_{TODAY}.csv'),encoding='utf-8-sig')))
print('在池清单',len(pool),'动作分布',dict(collections.Counter(r['动作'] for r in pool)))
print('分学科',dict(collections.Counter(r['学科'] for r in pool)))
con.close()
