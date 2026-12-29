import sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import importlib, pick_rules; importlib.reload(pick_rules)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
expr = pick_rules.cond('q','r.subject')
sql = "select q.id, substr(q.stem,1,18), case when " + expr + " then 1 else 0 end from questions q join resources r on r.id=q.resource_id where coalesce(trim(r.subject),'')='' limit 3"
for r in cur.execute(sql): print('  空科目题规则判定(1=合格)', r)
sql2 = "select q.id, substr(q.stem,1,18), case when " + expr + " then 1 else 0 end from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=1 limit 2"
for r in cur.execute(sql2): print('  数学正常题对照', r)
