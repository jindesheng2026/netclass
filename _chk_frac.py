# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('含 ⅓ 类 Unicode 分数的题:', c.execute("select count(*) from questions where pickable=1 and stem like '%⅓%'").fetchone()[0])
    print('含 (1/3) 的:', c.execute("select count(*) from questions where pickable=1 and stem like '%(1/3)%'").fetchone()[0])
    print('含 \\frac 的:', c.execute("select count(*) from questions where pickable=1 and stem like '%\\\\frac%'").fetchone()[0])
    r=c.execute("select id,substr(stem,1,120) from questions where pickable=1 and stem like '%⅓%' limit 2").fetchall()
    for x in r: print('#%d %s'%(x[0], x[1].replace(chr(10),'~')))
    r=c.execute("select id,substr(stem,1,120) from questions where pickable=1 and stem like '%(1/3)%' limit 2").fetchall()
    for x in r: print('#%d %s'%(x[0], x[1].replace(chr(10),'~')))
    # 拍平分式还原台账看一眼
    try:
        import csv
        rows=list(csv.reader(open(r'E:\jin\netclass\data\export\拍平分式还原_20261214.csv',encoding='utf-8-sig')))
        print('台账行数',len(rows),'表头',rows[0])
        print('样本',rows[1][:6] if len(rows)>1 else '')
    except Exception as e: print('台账读取失败',e)
