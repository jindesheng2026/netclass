import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('=== is_calc=1 且 category=教辅 且 a>=3')
for r in cur.execute("select id,name,question_count,answer_count,ext,stage,grade,path from resources where is_calc=1 and category='教辅' and coalesce(answer_count,0)>=3"):
    print(' ',r[0],(r[1] or '')[:56],'q=%s a=%s'%(r[2],r[3]),r[4],r[5],r[6]); print('     ',r[7][:100])
print('=== 教辅按 a>=3 计数')
print(cur.execute("select count(*) from resources where is_calc=1 and category='教辅' and coalesce(answer_count,0)>=3").fetchone())
