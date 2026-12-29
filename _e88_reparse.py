# -*- coding: utf-8 -*-
"""D438 step4: 现引擎重解析该卷看是否还丢指数 + 库里 ^ 写法统计"""
import os
import sys
import sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db
import parser

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = con.cursor()
print('库内 ^20 写法：', cur.execute("select count(*) from questions where stem like '%^20%'").fetchone()[0])
print('库内 ²⁰²² 写法：', cur.execute("select count(*) from questions where stem like '%²⁰²²%'").fetchone()[0])
print('库内 2022* 无上标（字母+2022）：', cur.execute(
    "select count(*) from questions where stem glob '*[A-Za-z]2022*'").fetchone()[0])
con.close()

rows = db.qall('select id,path,name,ext,subject,grade from resources where id=735883')
r = rows[0]
if hasattr(r, 'keys'):
    r = dict(r)
res = parser.parse_resource({'id': r['id'], 'path': r['path'], 'name': r['name'],
                             'ext': r['ext'], 'subject': r['subject'], 'grade': r['grade']})
print('解析返回字段', type(res), len(res))
qs = res[1] if isinstance(res, tuple) else res
print('题数', len(qs))
for q in qs:
    st = q.get('stem') or ''
    if '2022' in st or '²⁰²²' in st:
        print('---')
        print(st[:200])
