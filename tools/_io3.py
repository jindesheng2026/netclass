import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
print('放开后仍被教辅挡住的卷')
for r in cur.execute("""select id,name,coalesce(question_count,0),coalesce(answer_count,0) from resources
 where is_calc=1 and category='教辅' and coalesce(internal_only,0)=0"""): print(r)
print('is_calc internal_only 剩余', cur.execute("select count(*) from resources where is_calc=1 and coalesce(internal_only,0)=1").fetchone()[0])
