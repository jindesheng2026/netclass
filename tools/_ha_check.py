# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
Q = lambda s: con.execute(s).fetchall()
print("数学 answer 非空:", Q("select count(*) c from questions q join resources r on r.id=q.resource_id where r.subject='数学' and coalesce(trim(q.answer),'')<>''")[0]['c'])
print("数学 has_answer=1:", Q("select count(*) c from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.has_answer=1")[0]['c'])
print("answer非空但has_answer=0:", Q("select count(*) c from questions q join resources r on r.id=q.resource_id where r.subject='数学' and coalesce(trim(q.answer),'')<>'' and q.has_answer=0")[0]['c'])
print("has_answer=1但answer空:", Q("select count(*) c from questions where has_answer=1 and coalesce(trim(answer),'')=''")[0]['c'])
print("\n答案示例（answer非空/标记无答案）：")
for r in Q("""select q.id,q.qtype,substr(q.answer,1,40) a from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')<>'' and q.has_answer=0 limit 6"""):
    print("  #%s [%s] %s" % (r['id'], r['qtype'], r['a']))
con.close()
