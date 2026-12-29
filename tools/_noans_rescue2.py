# -*- coding: utf-8 -*-
"""③④ 换算法：先物化有答案题的指纹集合，再比对缺答案题"""
import sqlite3, sys, time
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
t0 = time.time()
cur.execute("create temp table _ansfp as select distinct f.fp from question_fp f join questions q on q.id=f.qid where q.has_answer=1")
cur.execute("create index if not exists ix_ansfp on _ansfp(fp)")
print("有答案题指纹 %d 个，建表 %.0fs" % (cur.execute("select count(*) from _ansfp").fetchone()[0], time.time()-t0))
cur.execute("create temp table _miss as select q.id qid, f.fp from questions q join question_fp f on f.qid=q.id where q.pickable=1 and q.has_answer=0")
cur.execute("create index if not exists ix_miss on _miss(fp)")
n = cur.execute("select count(*) from _miss where fp in (select fp from _ansfp)").fetchone()[0]
print("③ 缺答案但同题在别处有答案:", n, "  累计 %.0fs" % (time.time()-t0))
row = cur.execute("""select count(*) from resources r where r.answer_count=0 and exists(
   select 1 from resources x where x.id<>r.id
     and substr(x.path,1,length(x.path)-length(x.name))=substr(r.path,1,length(r.path)-length(r.name))
     and (x.name like '%答案%' or x.name like '%解析%' or x.name like '%详解%'))""").fetchone()[0]
print("④ 同目录有答案版文件的空答案卷:", row, "  累计 %.0fs" % (time.time()-t0))
row = cur.execute("""select count(*) from resources r where r.answer_count=0 and exists(
   select 1 from resources x where x.id<>r.id
     and substr(x.path,1,length(x.path)-length(x.name))=substr(r.path,1,length(r.path)-length(r.name))
     and x.name like replace(replace(r.name,'.docx',''),'.doc','') || '%')""").fetchone()[0]
print("④b 同目录同名前缀的兄弟卷（含答案/学生版配对）:", row, "  累计 %.0fs" % (time.time()-t0))
