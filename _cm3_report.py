# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=180)
G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"
q1 = """SELECT count(*), sum(CASE WHEN a.rate>=0.95 THEN 1 ELSE 0 END), sum(CASE WHEN a.rate>=0.7 AND a.rate<0.95 THEN 1 ELSE 0 END),
 sum(CASE WHEN a.rate>=0.4 AND a.rate<0.7 THEN 1 ELSE 0 END), sum(CASE WHEN a.rate>0 AND a.rate<0.4 THEN 1 ELSE 0 END), sum(CASE WHEN a.rate=0 THEN 1 ELSE 0 END)
 FROM (SELECT q.resource_id, avg(q.has_answer) rate FROM questions q JOIN resources r ON r.id=q.resource_id WHERE """ + G + """ AND q.pickable=1 GROUP BY q.resource_id) a"""
r = c.execute(q1).fetchone()
print(u'在池卷 %d｜95%%+ %d｜70-95%% %d｜40-70%% %d｜1-40%% %d｜0 %d' % r)
print(u'A 类剩余（卷内有答案但题缺）:', c.execute("""SELECT count(DISTINCT q.resource_id) FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0""").fetchone()[0])
print(u'B 类（整卷无答案）:', c.execute("""SELECT count(DISTINCT q.resource_id) FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)=0""").fetchone()[0])
print(u'补题快照/答案回填备份:', c.execute('SELECT count(*) FROM _cm3_add_bak_20261212').fetchone()[0],
      c.execute("SELECT count(*) FROM _cm3_bak_20261212").fetchone()[0])
