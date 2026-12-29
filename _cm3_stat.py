# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=180)
G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"
print(u'初中数学 卷/题/有答案:', c.execute(
    "SELECT count(DISTINCT q.resource_id),count(*),sum(q.has_answer) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE " + G).fetchone())
print(u'在池总 / 在池无答案:', c.execute(
    "SELECT sum(q.pickable),sum(q.pickable=1 AND q.has_answer=0) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE " + G).fetchone())
print(u'CM3 动作计数:', c.execute("SELECT action,count(*) FROM q_review_log WHERE code='CM3' GROUP BY action").fetchall())
print(u'同步 resources 计数 ...')
c.execute("""UPDATE resources SET
    question_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id),
    answer_count=(SELECT count(*) FROM questions q WHERE q.resource_id=resources.id AND q.has_answer=1)
    WHERE subject='数学' AND grade IN ('七年级','八年级','九年级')""")
c.commit()
print(u'完成')
