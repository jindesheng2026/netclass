# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
W = u"""
SELECT count(*) FROM (SELECT r.id FROM resources r JOIN questions q ON q.resource_id=r.id
WHERE q.has_answer=0 AND q.pickable=1 AND (%s) GROUP BY r.id)"""
for label, cond in [
    (u'卷名含 专题/汇编/合集/分册/全套/单元测试', u"r.name LIKE '%专题%' OR r.name LIKE '%汇编%' OR r.name LIKE '%合集%' OR r.name LIKE '%分册%' OR r.name LIKE '%全套%' OR r.name LIKE '%单元测试%'"),
    (u'卷名含 答案', u"r.name LIKE '%答案%'"),
    (u'卷名含 复习/训练', u"r.name LIKE '%复习%' OR r.name LIKE '%训练%'"),
    (u'全部有无答案题的卷', u"1=1"),
]:
    n = c.execute(W % cond).fetchone()[0]
    print(u'%-32s %6d 卷' % (label, n))
