# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
# 取 C0 样本：把上面的 CASE 简化，只找未命中的
rows = c.execute("""
select q.id, q.resource_id, q.qtype, length(q.stem) L, q.cond_bad, q.opts_bad, q.has_answer,
       substr(q.stem,1,90) s, r.subject, r.internal_only, r.category, r.dup_of, r.stage
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>''
  and coalesce(r.internal_only,0)=0
  and coalesce(r.category,'')<>'教辅'
  and coalesce(trim(r.dup_of),'')=''
  and length(trim(q.stem))>=8
  and q.stem not like '%%典型例题%%' and q.stem not like '%%知识梳理%%'
  and q.stem not like '%%方法点拨%%' and q.stem not like '%%考点归纳%%'
  and q.stem not like '%%例题%%' and q.stem not like '%%【例%%'
  and not (length(q.stem)>150 and q.stem not like '%%求%%' and q.stem not like '%%计算%%'
    and q.stem not like '%%解%%' and q.stem not like '%%证明%%' and q.stem not like '%%化简%%'
    and q.stem not like '%%判断%%' and q.stem not like '%%？%%' and q.stem not like '%%?%%'
    and q.stem not like '%%（%%）%%' and q.stem not like '%%（ ）%%')
  and not (q.stem like '%%如图%%' and q.stem not like '%%【IMG:%%'
    and (q.images is null or q.images='' or q.images='[]'))
  and coalesce(q.opts_bad,0)=0 and coalesce(q.cond_bad,0)=0
  and length(q.stem) <= case when q.qtype in ('solve','proof','解答','计算') then 2500
      when q.qtype='fill' then 800 when q.qtype in ('judge','multi') then 600 else 800 end
limit 12
""" % NON).fetchall()
print("C0 样本 %d 条：" % len(rows))
for r in rows:
    print("\n#%s 卷%s %s len=%d has_ans=%s" % (r['id'], r['resource_id'], r['qtype'], r['L'], r['has_answer']))
    print("   ", repr(r['s']))
c.close()
