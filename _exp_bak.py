# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute("drop table if exists _exp_bak")
    c.execute("create table _exp_bak as select * from questions where resource_id=735578")
    c.commit()
    print('备份 _exp_bak',c.execute('select count(*) from _exp_bak').fetchone()[0],'行')
    print('旧池内',c.execute('select sum(pickable) from questions where resource_id=735578').fetchone()[0])
