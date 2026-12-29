# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
SRC = r'D:\资料库\01 教学资源\初中\七年级\数学'
print('count like:', c.execute("select count(*) from resources where path like ?", (SRC + '%',)).fetchone()[0])
print('count like 反斜杠前:', c.execute("select count(*) from resources where path like ?", ('%初中\\七年级\\数学%',)).fetchone()[0])
print('max id:', c.execute('select max(id) from resources').fetchone()[0])
print('最近 3 条:', c.execute("select id,path,parse_status from resources order by id desc limit 3").fetchall())
