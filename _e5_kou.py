import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
c=db.connect()
row=c.execute("""select
  sum(case when (name like '%口算%' or name like '%题卡%' or name like '%竖式%') and question_count>0 then 1 else 0 end) ks_vol,
  sum(case when (name like '%口算%' or name like '%题卡%' or name like '%竖式%') and question_count>0 then question_count else 0 end) ks_q,
  sum(case when question_count>0 then 1 else 0 end) tot_vol,
  sum(case when question_count>0 then question_count else 0 end) tot_q
 from resources""").fetchone()
print("口算/题卡/竖式卷 %s 卷 / %s 题"%(row[0],row[1]))
print("全部有题卷 %s 卷 / %s 题"%(row[2],row[3]))
print("占比 卷 %.1f%%  题 %.1f%%"%(100*row[0]/row[2],100*row[1]/row[3]))
q=c.execute("""select grade,subject,count(*),sum(question_count) from resources
 where (name like '%口算%' or name like '%题卡%' or name like '%竖式%') and question_count>0
 group by grade,subject order by sum(question_count) desc limit 8""").fetchall()
for r in q: print("  %s %s  %s卷 %s题"%(r[0],r[1],r[2],r[3]))
