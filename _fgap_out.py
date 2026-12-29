# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
rows=list(csv.DictReader(open(r'data\export\公式空位_待出池清单_20261213.csv',encoding='utf-8-sig')))
ids=[int(r['qid']) for r in rows]
print('清单',len(ids))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    cur=[r[0] for r in c.execute('select id from questions where pickable=1 and id in (%s)'%','.join(str(x) for x in ids)).fetchall()]
    print('仍池内',len(cur),'已因他因出池',len(ids)-len(cur))
    c.execute('drop table if exists _fgap_out_bak')
    c.execute('create table _fgap_out_bak as select * from questions where id in (%s)'%','.join(str(x) for x in cur))
    print('备份',c.execute('select count(*) from _fgap_out_bak').fetchone()[0])
    c.execute("update questions set pickable=0,txt_bad='题干公式空位(矢量未抽取)',txt_reason='PDF 矢量公式层未抽取，题干数值变空位' where id in (%s)"%','.join(str(x) for x in cur))
    c.commit()
    print('出池后 池内',c.execute('select sum(pickable) from questions').fetchone()[0])
