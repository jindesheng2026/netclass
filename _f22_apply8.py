# -*- coding: utf-8 -*-
"""D439 第二批：v8 处理残余装饰行"""
import importlib.util
import sqlite3

spec = importlib.util.spec_from_file_location('m8', r'E:\jin\netclass\_f21_strip8.py')
m8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m8)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
rows = cur.execute("select id,stem from questions where stem like '%（学生版）%' or stem like '%（解析版）%' or stem like '%👉%'").fetchall()
n = 0
for r in rows:
    new, notes, ch = m8.strip_decoration(r['stem'])
    if ch and new != r['stem']:
        cur.execute('replace into _d439_bak values(?,?,?,?)', (r['id'], r['stem'], new, 'v8'))
        cur.execute('update questions set stem=? where id=?', (new, r['id']))
        n += 1
con.commit()
print('第二批写库', n)
print('残余 stem 学生版 %d 解析版 %d 箭头 %d' % (
    cur.execute("select count(*) from questions where stem like '%（学生版）%'").fetchone()[0],
    cur.execute("select count(*) from questions where stem like '%（解析版）%'").fetchone()[0],
    cur.execute("select count(*) from questions where stem like '%👉%'").fetchone()[0]))
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0],
      '备份总数', cur.execute('select count(*) from _d439_bak').fetchone()[0])
con.close()
