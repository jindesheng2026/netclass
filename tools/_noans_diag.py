# -*- coding: utf-8 -*-
"""池内缺答案诊断：按来源格式/题型/卷内是否有答案/解析是否含答案线索分层"""
import sqlite3, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c = con.execute
print("== 缺答案题按来源格式")
for ext, n, a in c("""select r.ext,count(*),sum(q.has_answer=1) from questions q join resources r on r.id=q.resource_id
                       where q.pickable=1 group by r.ext order by 2 desc"""):
    print("  %-5s 池 %7d 缺 %7d (%.0f%%)" % (ext, n, n-(a or 0), 100.0*(n-(a or 0))/n))
print("== 缺答案题按题型")
for t, n in c("""select q.qtype,count(*) from questions q where q.pickable=1 and q.has_answer=0 group by 1 order by 2 desc"""):
    print("  %-7s %7d" % (t, n))
print("== 缺答案题：解析字段情况")
for label, cond in [("解析空", "length(trim(coalesce(analysis,'')))<2"),
                    ("解析含故选", "analysis like '%故选%'"),
                    ("解析含答案：", "analysis like '%答案%'"),
                    ("解析含【分析】", "analysis like '%【分析】%'"),
                    ("解析有内容但无线索", "length(trim(coalesce(analysis,'')))>=2 and analysis not like '%答案%' and analysis not like '%故选%' and analysis not like '%【分析】%'")]:
    print("  %-12s %7d" % (label, c("select count(*) from questions where pickable=1 and has_answer=0 and "+cond).fetchone()[0]))
print("== 缺答案题的卷：整卷无答案 vs 卷内部分缺")
tot = c("select count(distinct resource_id) from questions where pickable=1 and has_answer=0").fetchone()[0]
whole = c("""select count(*) from (select resource_id from questions q group by resource_id
              having sum(has_answer=1)=0) t join resources r on r.id=t.resource_id where r.answer_count=0""").fetchone()[0]
print("  涉及卷 %d；其中 answer_count=0 的整卷无答案卷 %d" % (tot, whole))
print("== 缺答案且 src_noans 标记")
print("  src_noans=1:", c("""select count(*) from questions q join resources r on r.id=q.resource_id
                            where q.pickable=1 and q.has_answer=0 and r.src_noans=1""").fetchone()[0])
print("== 缺答案题的 answer 字段真实情况")
for label, cond in [("answer 空/NULL","(answer is null or trim(answer)='')"),("answer 非空","trim(coalesce(answer,''))<>''")]:
    print("  %-12s %7d" % (label, c("select count(*) from questions where pickable=1 and has_answer=0 and "+cond).fetchone()[0]))
