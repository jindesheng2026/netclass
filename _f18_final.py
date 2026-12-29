# -*- coding: utf-8 -*-
"""D439 终检 + 页面渲染检查"""
import os
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import golden

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
print('池量 %d  全库 %d  manual_block %d  txt_bad在池 %d' % (
    cur.execute('select count(*) from questions where pickable=1').fetchone()[0],
    cur.execute('select count(*) from questions').fetchone()[0],
    cur.execute('select count(*) from manual_block').fetchone()[0],
    cur.execute('select count(*) from questions where txt_bad=1 and pickable=1').fetchone()[0]))
print('备份 stem %d 选项 %d 解析 %d' % (
    cur.execute('select count(*) from _d439_bak').fetchone()[0],
    cur.execute('select count(*) from _d439_o_bak').fetchone()[0],
    cur.execute('select count(*) from _d439_a_bak').fetchone()[0]))
print('残余 stem 学生版 %d 解析版 %d 箭头 %d' % (
    cur.execute("select count(*) from questions where stem like '%（学生版）%'").fetchone()[0],
    cur.execute("select count(*) from questions where stem like '%（解析版）%'").fetchone()[0],
    cur.execute("select count(*) from questions where stem like '%👉%'").fetchone()[0]))
con.close()

golden.check_truth()

import app
c = app.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
for qid in (1900569, 1890211):
    r = c.get('/q/%d' % qid)
    t = r.get_data(as_text=True)
    print('/q/%d -> %s  含学生版=%s 含箭头=%s' % (qid, r.status_code, '（学生版）' in t, '👉' in t))
for path in ('/teacher', '/qc'):
    r = c.get(path)
    print('%s -> %s' % (path, r.status_code))
