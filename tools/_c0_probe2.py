# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
print("--- 占位题干")
for kw in ('题干缺失','仅存答案','待补','略'):
    n, = c.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
      where coalesce(r.subject,'') in %s and q.pickable=0 and q.stem like ?""" % NON, ('%%%s%%' % kw,)).fetchone()
    print("   %-8s %d" % (kw, n))
print("\n--- C0 的 stem 前缀分布（前 18 字）")
rows = c.execute("""
select substr(trim(q.stem),1,18) p, count(*) n from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(r.internal_only,0)=0
  and coalesce(r.category,'')<>'教辅' and coalesce(trim(r.dup_of),'')=''
  and length(trim(q.stem))>=8 and coalesce(q.opts_bad,0)=0 and coalesce(q.cond_bad,0)=0
  and length(q.stem) <= case when q.qtype in ('solve','proof','解答','计算') then 2500
      when q.qtype='fill' then 800 when q.qtype in ('judge','multi') then 600 else 800 end
  and q.stem not like '%%典型例题%%' and q.stem not like '%%知识梳理%%' and q.stem not like '%%方法点拨%%'
  and q.stem not like '%%考点归纳%%' and q.stem not like '%%例题%%' and q.stem not like '%%【例%%'
  and not (length(q.stem)>150 and q.stem not like '%%求%%' and q.stem not like '%%计算%%' and q.stem not like '%%解%%'
    and q.stem not like '%%证明%%' and q.stem not like '%%化简%%' and q.stem not like '%%判断%%'
    and q.stem not like '%%？%%' and q.stem not like '%%?%%' and q.stem not like '%%（%%）%%' and q.stem not like '%%（ ）%%')
  and not (q.stem like '%%如图%%' and q.stem not like '%%【IMG:%%' and (q.images is null or q.images='' or q.images='[]'))
group by p order by n desc limit 18""" % NON).fetchall()
for p, n in rows:
    print("   %6d  %r" % (n, p))
c.close()
