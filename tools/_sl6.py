import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
for r in cur.execute("""select id,name,grade,stage,question_count,answer_count,parse_status from resources
  where is_calc=1 and question_count>100 and answer_count>100 and coalesce(dup_of,'')='' order by question_count desc limit 5"""): print(r)
