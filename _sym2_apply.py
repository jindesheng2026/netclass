# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
FIELDS=('stem','options','answer','analysis')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 统计
    nD=c.execute("select count(*) from questions where pickable=1 and (stem like '%Ð%' or options like '%Ð%' or answer like '%Ð%' or analysis like '%Ð%')").fetchone()[0]
    nC=c.execute("select count(*) from questions where pickable=1 and (stem like '%¢%' or options like '%¢%' or answer like '%¢%' or analysis like '%¢%')").fetchone()[0]
    nBoth=c.execute("select count(*) from questions where pickable=1 and ((stem like '%Ð%' or options like '%Ð%' or answer like '%Ð%' or analysis like '%Ð%') and (stem like '%¢%' or options like '%¢%' or answer like '%¢%' or analysis like '%¢%'))").fetchone()[0]
    print('Ð 题数',nD,'| ¢ 题数',nC,'| 交集',nBoth,'| 合计',nD+nC-nBoth)
    # 备份
    c.execute("create table if not exists _sym2_bak as select * from questions where 0")
    c.execute("delete from _sym2_bak")
    c.execute("""insert into _sym2_bak select * from questions where pickable=1 and
                 (stem like '%Ð%' or options like '%Ð%' or answer like '%Ð%' or analysis like '%Ð%'
                  or stem like '%¢%' or options like '%¢%' or answer like '%¢%' or analysis like '%¢%')""")
    # 逐字段 replace
    for f in FIELDS:
        c.execute("update questions set {}=replace({},'Ð','∠') where pickable=1 and {} like '%Ð%'".format(f,f,f))
        c.execute("update questions set {}=replace({},'¢','′') where pickable=1 and {} like '%¢%'".format(f,f,f))
    c.commit()
    rD=c.execute("select count(*) from questions where pickable=1 and (stem like '%Ð%' or options like '%Ð%' or answer like '%Ð%' or analysis like '%Ð%')").fetchone()[0]
    rC=c.execute("select count(*) from questions where pickable=1 and (stem like '%¢%' or options like '%¢%' or answer like '%¢%' or analysis like '%¢%')").fetchone()[0]
    bak=c.execute("select count(*) from _sym2_bak").fetchone()[0]
    print('替换后残留 Ð',rD,'| ¢',rC,'| 备份',bak)
    for qid in (1853279,1859176,1848642,1888756):
        s=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        print(qid,'|',s[:80].replace('\n','⏎'))
