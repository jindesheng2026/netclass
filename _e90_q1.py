# -*- coding: utf-8 -*-
"""D438 报题 #1763644 单题回写 + 同卷复核"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

row = cur.execute('select id,resource_id,stem,answer,analysis,has_answer,pickable from questions where id=1763644').fetchone()
print('旧：', row['stem'])
old = row['stem']
new = old.replace(u'x2022', u'x²⁰²²').replace(u'y2022', u'y²⁰²²')
print('新：', new)

cur.execute('drop table if exists _d438_q1_bak')
cur.execute('create table _d438_q1_bak(id integer primary key, stem_old text, stem_new text)')
cur.execute('insert into _d438_q1_bak values(?,?,?)', (1763644, old, new))
cur.execute('update questions set stem=? where id=1763644', (new,))
con.commit()
print('已改，复核：', cur.execute('select stem from questions where id=1763644').fetchone()['stem'])

print('\n同卷其余含 2022/2021 的题：')
for r in cur.execute("""select id,seq,stem from questions where resource_id=735883
                        and (stem like '%2022%' or stem like '%2021%' or stem like '%2020%')"""):
    print(' #%s seq%s %s' % (r['id'], r['seq'], (r['stem'] or '')[:120]))
print('\n全卷题数', cur.execute('select count(*) from questions where resource_id=735883').fetchone()[0])
con.close()
