# -*- coding: utf-8 -*-
"""D439b 选项/解析同类装饰行写库（fetchall 版）"""
import json
import re
import sqlite3
import importlib.util

spec = importlib.util.spec_from_file_location('m', r'E:\jin\netclass\_f12_strip7.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
CJK = re.compile(u'[\u4e00-\u9fff]')
KEY = (u'（学生版）', u'（解析版）', u'👉')

rows = cur.execute("select id,options,analysis from questions where options like '%（学生版）%'"
                   " or options like '%（解析版）%' or options like '%👉%'"
                   " or analysis like '%（学生版）%' or analysis like '%（解析版）%' or analysis like '%👉%'").fetchall()
print('待查行', len(rows))

cur.execute('drop table if exists _d439_o_bak')
cur.execute('create table _d439_o_bak(id integer primary key, old text, new text)')
cur.execute('drop table if exists _d439_a_bak')
cur.execute('create table _d439_a_bak(id integer primary key, old text, new text)')

no = na = 0
for r in rows:
    if r['options'] and any(k in r['options'] for k in KEY):
        try:
            ops = json.loads(r['options'])
        except Exception:
            ops = None
        if isinstance(ops, list):
            new, hit = [], False
            for o in ops:
                n2 = o
                if isinstance(o, str) and any(k in o for k in KEY):
                    t, notes, ch = m.strip_decoration(o)
                    if ch and len(t.strip()) >= 6 and len(CJK.findall(t)) >= 2:
                        n2, hit = t, True
                new.append(n2)
            if hit:
                js = json.dumps(new, ensure_ascii=False)
                cur.execute('insert into _d439_o_bak values(?,?,?)', (r['id'], r['options'], js))
                cur.execute('update questions set options=? where id=?', (js, r['id']))
                no += 1
    if r['analysis'] and any(k in r['analysis'] for k in KEY):
        t, notes, ch = m.strip_decoration(r['analysis'])
        if ch and len(t.strip()) >= 12:
            cur.execute('insert into _d439_a_bak values(?,?,?)', (r['id'], r['analysis'], t))
            cur.execute('update questions set analysis=? where id=?', (t, r['id']))
            na += 1
con.commit()
print('选项写库 %d，解析写库 %d' % (no, na))
print('残余 选项 %d，解析 %d' % (
    cur.execute("select count(*) from questions where options like '%（学生版）%' or options like '%（解析版）%' or options like '%👉%'").fetchone()[0],
    cur.execute("select count(*) from questions where analysis like '%（学生版）%' or analysis like '%（解析版）%' or analysis like '%👉%'").fetchone()[0]))
con.close()
