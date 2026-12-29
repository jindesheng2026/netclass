import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('id | name | q | a | int | stage | grade | dup_of | status')
for r in cur.execute("""select id,name,question_count,answer_count,internal_only,stage,grade,dup_of,parse_status
   from resources where is_calc=1 and category in ('教辅','教辅整书') order by coalesce(answer_count,0) desc"""):
    print(r[0],(r[1] or '')[:44],'q=%s a=%s int=%s'%(r[2],r[3],r[4]),r[5],r[6],'dup=%s'%r[7],r[8])
