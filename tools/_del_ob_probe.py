# -*- coding: utf-8 -*-
import sys, sqlite3, os
sys.path.insert(0, r"E:\jin\netclass")
import mark_opts_bad as M
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
print("车检前 questions:", con.execute("select count(*) from questions").fetchone()[0], " resources:", con.execute("select count(*) from resources").fetchone()[0])
ids = [r[0] for r in con.execute("select id from questions where coalesce(opts_bad,0)=1")]
print("待删 opts_bad=1:", len(ids))
# 涉及卷
rids = [r[0] for r in con.execute("select distinct resource_id from questions where coalesce(opts_bad,0)=1")]
print("涉及卷:", len(rids))
# 删除后变空卷
ph = ','.join('?'*len(rids))
empty_after = con.execute("""select count(*) from resources r where r.id in (%s)
  and (select count(*) from questions q where q.resource_id=r.id and coalesce(q.opts_bad,0)=0)=0""" % ph, rids).fetchone()[0]
print("删后变空卷:", empty_after)
# 这些卷里留下的题数分布
tot_after = con.execute("select count(*) from questions where coalesce(opts_bad,0)<>1").fetchone()[0]
print("删后剩余题:", tot_after)
# 媒体目录
dirs = 0
for r in con.execute("select id from resources where id in (%s)" % ph, rids):
    p = os.path.join(r"E:\jin\netclass\data\media", str(r['id']))
    if os.path.isdir(p): dirs += 1
print("涉及已有媒体目录:", dirs)
# 指纹
print("相关指纹行:", con.execute("select count(*) from question_fp where qid in (select id from questions where coalesce(opts_bad,0)=1)").fetchone()[0])
# 分学科/题型
print("\n按学科题型：")
for r in con.execute("""select r.subject s, q.qtype t, count(*) c from questions q join resources r on r.id=q.resource_id
  where coalesce(q.opts_bad,0)=1 group by 1,2 order by 3 desc limit 10"""):
    print("  %-4s %-7s %d" % (r['s'], r['t'], r['c']))
con.close()
