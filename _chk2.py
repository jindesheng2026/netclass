# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('总题', c.execute('select count(*) from questions').fetchone()[0], 'maxid', c.execute('select max(id) from questions').fetchone()[0])
    print('resources', c.execute('select count(*) from resources').fetchone()[0])
    print('近1小时新增题', c.execute("select count(*) from questions where id > 0 and resource_id in (select id from resources where created_at > datetime('now','-1 day','localtime'))").fetchone()[0])
    for t in c.execute("select name from sqlite_master where type='table' and name like '_%bak%' order by name").fetchall(): pass
    print('备份表数', c.execute("select count(*) from sqlite_master where type='table' and name like '_%bak%'").fetchone()[0])
