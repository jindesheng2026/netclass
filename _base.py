# -*- coding: utf-8 -*-
import db
with db.db() as c:
    print('pickable', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('bak表存在', c.execute("select name from sqlite_master where name='_absorb_bak'").fetchall())
