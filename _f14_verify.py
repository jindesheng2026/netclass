# -*- coding: utf-8 -*-
"""D439 验收"""
import os
import re
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import sqlite3
import golden

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

for qid in (1900569, 1890211):
    print('#%s 尾: %s' % (qid, cur.execute('select stem from questions where id=?', (qid,)).fetchone()['stem'][-90:]))

print('\n残余：stem 含（学生版）%d，含（解析版）%d，含👉 %d' % (
    cur.execute("select count(*) from questions where stem like '%（学生版）%'").fetchone()[0],
    cur.execute("select count(*) from questions where stem like '%（解析版）%'").fetchone()[0],
    cur.execute("select count(*) from questions where stem like '%👉%'").fetchone()[0]))
print('池量 %d，全库 %d，manual_block %d，txt_bad 在池 %d' % (
    cur.execute('select count(*) from questions where pickable=1').fetchone()[0],
    cur.execute('select count(*) from questions').fetchone()[0],
    cur.execute('select count(*) from manual_block').fetchone()[0],
    cur.execute('select count(*) from questions where txt_bad=1 and pickable=1').fetchone()[0]))
print('备份 %d' % cur.execute('select count(*) from _d439_bak').fetchone()[0])
con.close()

golden.check_truth()
golden.check_base()
