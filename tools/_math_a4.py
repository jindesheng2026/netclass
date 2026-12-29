# -*- coding: utf-8 -*-
"""数学题专项分析 —— 第四层：答案缺失的真实结构"""
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row

print("=== 答案缺失结构（数学 %d 题）===" % con.execute(
 "select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学'").fetchone()[0])

q = """select
 count(*) tot,
 sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end) noans,
 sum(case when coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))>10 then 1 else 0 end) noans_hasana,
 sum(case when coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))<=10 then 1 else 0 end) noans_noana,
 sum(case when coalesce(trim(q.answer),'')<>'' then 1 else 0 end) hasans,
 sum(case when coalesce(q.has_answer,0)=1 then 1 else 0 end) hasflag,
 sum(case when q.pickable=1 and coalesce(trim(q.answer),'')='' then 1 else 0 end) pk_noans,
 sum(case when q.pickable=1 and coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))<=10 then 1 else 0 end) pk_noans_noana
 from questions q join resources r on r.id=q.resource_id where r.subject='数学'"""
r = con.execute(q).fetchone()
print("总 %d | 答案空 %d (%.1f%%) | 其中解析有内容 %d | 解析也空 %d" % (
  r['tot'], r['noans'], 100.0*r['noans']/r['tot'], r['noans_hasana'], r['noans_noana']))
print("有答案 %d | has_answer 标记为 1 的 %d" % (r['hasans'], r['hasflag']))
print("可组卷且答案空 %d，其中解析也空 %d" % (r['pk_noans'], r['pk_noans_noana']))

print("\n--- 按题型（答案空 / 解析也空 / 可组卷答案空）")
for x in con.execute("""select q.qtype, count(*) n,
  sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end) noans,
  sum(case when coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))<=10 then 1 else 0 end) dead,
  sum(case when q.pickable=1 and coalesce(trim(q.answer),'')='' then 1 else 0 end) pk_noans
  from questions q join resources r on r.id=q.resource_id where r.subject='数学'
  group by q.qtype order by n desc"""):
    print("   %-8s 总数 %7d  答案空 %7d (%4.1f%%)  解析也空 %7d  可组卷无答案 %7d" % (
        x[0], x[1], x[2], 100.0*x[2]/x[1], x[3], x[4]))

print("\n--- 答案空 按卷分类")
for x in con.execute("""select coalesce(nullif(trim(r.category),''),'(空)') c, count(*) n,
  sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end) noans
  from questions q join resources r on r.id=q.resource_id where r.subject='数学'
  group by c order by n desc"""):
    print("   %-10s 总数 %7d  答案空 %7d (%4.1f%%)" % (x[0], x[1], x[2], 100.0*x[2]/x[1]))

print("\n--- 答案空 按年级")
for x in con.execute("""select coalesce(nullif(trim(r.grade),''),'(空)') g, count(*) n,
  sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end) noans
  from questions q join resources r on r.id=q.resource_id where r.subject='数学'
  group by g order by n desc"""):
    print("   %-8s 总数 %7d  答案空 %7d (%4.1f%%)" % (x[0], x[1], x[2], 100.0*x[2]/x[1]))

print("\n--- 答案空 的解析内容形态抽样")
for x in con.execute("""select q.id, q.qtype, substr(coalesce(q.analysis,''),1,90) a, substr(q.stem,1,60) s
 from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and coalesce(trim(q.answer),'')='' and length(coalesce(q.analysis,''))>10
   and q.pickable=1 limit 8"""):
    print("   #%s [%s]" % (x[0], x[1]))
    print("      解析:", (x['a'] or '').replace('\n', ' '))
    print("      题干:", (x['s'] or '').replace('\n', ' '))
con.close()
