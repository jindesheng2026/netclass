# -*- coding: utf-8 -*-
u"""看公式拆行在库里的真实形态"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=120); c.row_factory = sqlite3.Row
G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级') AND q.pickable=1"
print(u'题干含换行的初中数学在池题:', c.execute("SELECT count(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE " + G + " AND instr(q.stem, char(10))>0").fetchone()[0])
print(u'其中选择题:', c.execute("SELECT count(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE " + G + " AND instr(q.stem, char(10))>0 AND q.qtype='choice'").fetchone()[0])
rows = c.execute("SELECT q.id,q.resource_id,q.seq,q.stem FROM questions q JOIN resources r ON r.id=q.resource_id WHERE " + G +
                 " AND instr(q.stem, char(10))>0 AND q.qtype='choice' ORDER BY q.id DESC LIMIT 8").fetchall()
for x in rows:
    print(u'\n=== #%s 卷%s seq%s' % (x['id'], x['resource_id'], x['seq']))
    for ln in x['stem'].split('\n')[:8]:
        print(u'   |' + ln[:80])
