# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
BASE = """from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=0
 and coalesce(trim(r.dup_of),'')='' and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
 and coalesce(trim(r.stage),'') in ('小学','初中')
 and coalesce((select count(*) from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1),0)=0"""
tot = con.execute("select count(*) " + BASE).fetchone()[0]
print("资源层全过但 pickable=0：%d" % tot)
subs = []
subs.append(("cond_bad=1 已判废", "coalesce(q.cond_bad,0)=1"))
subs.append(("有 cond_reason 未置 cond_bad", "coalesce(q.cond_bad,0)=0 and coalesce(trim(q.cond_reason),'')<>''"))
subs.append(("题干<8 字", "length(trim(coalesce(q.stem,'')))<8"))
subs.append(("题干超长(>2500)", "length(coalesce(q.stem,''))>2500"))
subs.append(("选择题题干>320 字", "q.qtype='choice' and length(coalesce(q.stem,''))>320"))
subs.append(("题干含答案/解析标记", "(q.stem like '%【解析】%' or q.stem like '%【详解】%' or q.stem like '%【答案】%' or q.stem like '%故选%' or q.stem like '%解析：%' or q.stem like '%答案：%')"))
subs.append(("题干含例题类话术", "(q.stem like '%例题%' or q.stem like '%【例%')"))
subs.append(("说如图但无图", "q.stem like '%如图%' and (q.images is null or q.images in ('','[]'))"))
subs.append(("选择题无选项或<=2项", "q.qtype in ('choice','multi') and (q.options is null or q.options in ('','[]') or (length(q.options)-length(replace(q.options,',','')))<2)"))
subs.append(("选择题答案非A-E", "q.qtype='choice' and length(trim(coalesce(q.answer,'')))>2"))
subs.append(("opts_bad=1", "coalesce(q.opts_bad,0)=1"))
subs.append(("含U+FFFD", "instr(q.stem, char(65533))>0"))
subs.append(("含 - + - 塌陷", "instr(q.stem,'- + -')>0"))
subs.append(("卷首须知型题干", "(substr(q.stem,1,5) in ('测试范围','考试范围','难度系数','注意事项','试卷说明') or q.stem like '考生%')"))
rem="1=1"; s=0
for name, cond in subs:
    n = con.execute("select count(*) " + BASE + " and (" + rem + ") and coalesce((" + cond + "),0)=1").fetchone()[0]
    if n: print("   %-34s %7d" % (name, n))
    s += n; rem += " and coalesce((" + cond + "),0)=0"
other = con.execute("select count(*) " + BASE + " and (" + rem + ")").fetchone()[0]
print("   %-34s %7d" % ("其余", other))
print("   合计 %d" % (s + other))
print("\n--- 其余抽样 6 道")
for r in con.execute("select q.id, q.qtype, substr(q.stem,1,100) s " + BASE + " and (" + rem + ") limit 6"):
    print("   #%s [%s] %s" % (r[0], r[1], (r[2] or '').replace(chr(10),' ')))
con.close()
