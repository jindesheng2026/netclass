import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('=== is_calc 卷 answer_count 分布')
for r in cur.execute("""select case when coalesce(answer_count,0)>=3 then '>=3' else cast(coalesce(answer_count,0) as text) end k,count(*)
   from resources where is_calc=1 group by k order by 2 desc"""): print(' ',r)
print('=== is_calc 且 answer_count 1-2 的卷')
for r in cur.execute("select id,name,question_count,answer_count,category,stage,grade,ext from resources where is_calc=1 and coalesce(answer_count,0) between 1 and 2 order by answer_count"):
    print(' ',r[0],(r[1] or '')[:44],'q=%s a=%s'%(r[2],r[3]),r[4],r[5],r[6],r[7])
print('=== is_calc 按 category')
for r in cur.execute("select category,count(*),sum(answer_count) from resources where is_calc=1 group by 1 order by 2 desc"): print(' ',r)
