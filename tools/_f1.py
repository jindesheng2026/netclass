import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
r=cur.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
  q.pickable,q.cond_bad,q.cond_reason,q.has_answer,q.opts_bad,q.points from questions q where q.id=1840917""").fetchone()
if not r: print('题不存在'); raise SystemExit
print('题',r[0],'卷',r[1],'seq',r[2],'题型',r[3],'分值',r[14])
print('pickable=%s cond_bad=%s reason=%s has_answer=%s opts_bad=%s images=%s'%(r[9],r[10],r[11],r[12],r[13],r[8]))
print('--- 题干\n',r[4])
print('--- 选项\n',r[5])
print('--- 答案',repr(r[6]))
print('--- 解析前 600\n',(r[7] or '')[:600])
print('=== 卷')
for x in cur.execute("select id,name,path,question_count,answer_count,parse_status,stage,grade,subject,edition,category,internal_only,dup_of from resources where id=?",(r[1],)): print(x)
print('=== 卷内状态',cur.execute("select pickable,cond_bad,count(*) from questions where resource_id=? group by 1,2",(r[1],)).fetchall())
