import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
for r in cur.execute("select edition,count(*),sum(question_count) from resources where edition in ('通用','无','未知') or edition like '%通用%' group by 1"): print(r)
print('stage 空卷', cur.execute("select count(*) from resources where coalesce(stage,'')=''").fetchone())
print('stage=高中 但 grade 初中', cur.execute("select count(*) from resources where stage='高中' and grade in ('七年级','八年级','九年级')").fetchone())
