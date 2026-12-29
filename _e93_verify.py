# -*- coding: utf-8 -*-
"""D438 修复后复核"""
import re
import sqlite3
import collections

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

print('备份行', cur.execute('select count(*) from _d438_bak').fetchone()[0])
print('报题', cur.execute('select stem from questions where id=1763644').fetchone()['stem'])

rem = cur.execute("""select id,stem from questions where (stem glob '*[A-Za-z]20[0-9][0-9]*'
                        or stem glob '*[A-Za-z]19[0-9][0-9]*'
                        or stem glob '*[）)]20[0-9][0-9]*')""").fetchall()
print('残余候选', len(rem))
kill = re.compile(u'【(?:IMG|FIG):')
still = collections.Counter()
for r in rem:
    s = kill.sub(' ', r['stem'])
    if re.search(u'[A-Za-z）\\)](?:19|20)[0-9]{2}', s):
        still['y'] += 1
print('剔除图片标记后仍命中', still)

print('\n池量：', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('全库：', cur.execute('select count(*) from questions').fetchone()[0])
print('manual_block：', cur.execute('select count(*) from manual_block').fetchone()[0])
print('txt_bad=1 且在池：', cur.execute('select count(*) from questions where txt_bad=1 and pickable=1').fetchone()[0])
print('库内含 ²⁰²² 题：', cur.execute("select count(*) from questions where stem like '%²⁰²²%'").fetchone()[0])
con.close()
