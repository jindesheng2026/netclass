# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 1) 修 1927763 换行变体
    r=c.execute('select stem,answer,analysis from questions where id=1927763').fetchone()
    al=r[2] or ''
    al2=re.sub(r'(sin|cos|tan)2\s*\n\s*(30|45|60|90)°', lambda m: m.group(1)+'²'+m.group(2)+'°', al)
    if al2!=al:
        c.execute('insert into _sin2_bak select * from questions where id=1927763')
        c.execute('update questions set analysis=? where id=1927763',[al2])
        diffs=[(m.start(),al[max(0,m.start()-15):m.end()+10],al2[max(0,m.start()-15):m.end()+10]) for m in re.finditer(r'(sin|cos|tan)2\s*\n\s*(\d\d)°',al)]
        print('1927763 解析补修',len(diffs))
        for d in diffs: print('   ',d[1].replace('\n','\\n'),'->',d[2].replace('\n','\\n'))
    # 2) 查 1716677 同源带解析版本
    print('--- 1716677 同源 ---')
    for r2 in c.execute("select id,resource_id,seq,length(analysis),answer from questions where stem like '%将线段 OC 向正南方向平移%' or stem like '%将线段OC向正南方向平移%'").fetchall():
        print('  ',r2)
    # 3) 查 1258452 / 1893629 同源
    print('--- 1258452 同源 ---')
    for r3 in c.execute("select id,resource_id,seq,qtype,answer,analysis,substr(stem,1,120) from questions where stem like '%若 x%' and stem like '%x−y%'").fetchall(): print('  ',r3[:5],(r3[6] or '').replace('\n','\\n'))
    print('--- 1893629 同源 ---')
    for r4 in c.execute("select id,resource_id,seq,length(analysis) from questions where stem like '%户外遮阳篷%'").fetchall(): print('  ',r4)
