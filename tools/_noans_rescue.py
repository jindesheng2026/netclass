# -*- coding: utf-8 -*-
"""缺答案可救量测算：①answer字段有内容 ②解析含答案线索 ③同题指纹在别处有答案 ④同目录存在答案版文件"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c = con.execute
print("== ① answer 字段非空但 has_answer=0 的样本")
for r in c("select id,qtype,substr(answer,1,40) from questions where pickable=1 and has_answer=0 and trim(coalesce(answer,''))<>'' limit 8"):
    print("  #%s %-6s %s" % r)
print("   其中 answer 是纯字母且 qtype=choice:", c("""select count(*) from questions where pickable=1 and has_answer=0
        and qtype='choice' and trim(coalesce(answer,'')) glob '[ABCD][ABCD]*'""").fetchone()[0])
print("   其中 answer 是垃圾词（略/见解析/无/-/略）:", c("""select count(*) from questions where pickable=1 and has_answer=0
        and trim(coalesce(answer,'')) in ('略','见解析','无','-','—','解','答案','略。','见解析。')""").fetchone()[0])
print("== ② 解析含答案线索（可规则提取）")
print("   含 故选:", c("select count(*) from questions where pickable=1 and has_answer=0 and analysis like '%故选%'").fetchone()[0])
print("   含 答案：A-D:", c("""select count(*) from questions where pickable=1 and has_answer=0
        and analysis glob '*答案*[ABCD]*'""").fetchone()[0])
print("== ③ 同指纹在别处有答案")
n3 = c("""select count(*) from questions q where q.pickable=1 and q.has_answer=0
          and exists(select 1 from question_fp f1 join question_fp f2 on f1.fp=f2.fp and f2.qid<>f1.qid
                     join questions q2 on q2.id=f2.qid and q2.has_answer=1
                     where f1.qid=q.id)""").fetchone()[0]
print("   可跨卷救回:", n3)
print("== ④ 同目录存在疑似答案版文件")
print("   answer_count=0 的卷:", c("select count(*) from resources where answer_count=0").fetchone()[0])
n4 = c("""select count(*) from resources r where r.answer_count=0 and exists(
   select 1 from resources x where x.id<>r.id
     and substr(x.path,1,length(x.path)-length(x.name))=substr(r.path,1,length(r.path)-length(r.name))
     and (x.name like '%答案%' or x.name like '%解析%' or x.name like '%详解%'))""").fetchone()[0]
print("   同目录有答案版文件的卷:", n4)
