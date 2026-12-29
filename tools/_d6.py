import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('=== 教辅/教辅整书 题量>100')
for r in cur.execute("select id,name,question_count,answer_count,internal_only,stage,grade,ext,category from resources where category in ('教辅','教辅整书') and coalesce(question_count,0)>100 order by question_count desc"):
    print(' ',r[0],(r[1] or '')[:50],'q=%s a=%s int=%s'%(r[2],r[3],r[4]),r[5],r[6],r[7],r[8])
print('=== is_calc=1 且 category=教辅 全部计数', cur.execute("select count(*) from resources where is_calc=1 and category='教辅'").fetchone())
print('=== 教辅 中 is_calc=1 且 internal_only=1')
for r in cur.execute("select id,name,question_count,answer_count,parse_status from resources where is_calc=1 and category='教辅' and internal_only=1"):
    print(' ',r[0],(r[1] or '')[:50],'q=%s a=%s'%(r[2],r[3]),r[4])
