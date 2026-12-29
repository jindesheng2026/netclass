# -*- coding: utf-8 -*-
import sqlite3, collections
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
Q = lambda s: con.execute(s).fetchall()
tot = Q("select count(*) c from questions where coalesce(cond_bad,0)=1")[0]['c']
print("cond_bad=1 共", tot)
print("按学科：")
for r in Q("""select r.subject s, count(*) c from questions q join resources r on r.id=q.resource_id
  where coalesce(q.cond_bad,0)=1 group by 1 order by 2 desc"""):
    print("  %-4s %d" % (r['s'], r['c']))
print("按 cond_reason：")
for r in Q("""select coalesce(nullif(trim(cond_reason),''),'(空)') k, count(*) c from questions
  where coalesce(cond_bad,0)=1 group by 1 order by 2 desc limit 15"""):
    print("  %-30s %d" % (r['k'], r['c']))
print("\n样例 6 道：")
for r in Q("""select q.id,q.qtype,coalesce(q.cond_reason,'') cr,substr(replace(q.stem,char(10),' '),1,90) s
  from questions q where coalesce(q.cond_bad,0)=1 limit 6"""):
    print("  #%s [%s] 原因:%s\n    %s" % (r['id'], r['qtype'], r['cr'], r['s']))
con.close()
