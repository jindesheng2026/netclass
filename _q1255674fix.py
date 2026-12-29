# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _subx_bak as select * from questions where 0')
    c.execute('insert into _subx_bak select * from questions where id=?',[1255674])
    o=u'["x＝2", "x＝0", "x₁＝0，x₂＝﹣2", "x₁＝0，x₂＝2"]'
    c.execute('update questions set options=? where id=?',[o,1255674])
    c.commit()
    print('备份',c.execute('select count(*) from _subx_bak').fetchone()[0])
    print(c.execute('select options from questions where id=?',[1255674]).fetchone()[0])
