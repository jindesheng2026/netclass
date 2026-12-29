import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
print('grade 全量取值')
for r in cur.execute("select coalesce(grade,'(空)'),count(*) from resources group by 1 order by 2 desc limit 20"): print(r)
print('stage 全量', cur.execute("select coalesce(stage,'(空)'),count(*) from resources group by 1").fetchall())
print('空 grade 且 stage=高中 的卷名关键词分布')
for r in cur.execute("select case when name like '%必修%' then '必修' when name like '%选择性必修%' then '选必' when name like '%高考%' then '高考' else '其他' end k,count(*) from resources where stage='高中' and coalesce(grade,'')='' group by 1 order by 2 desc"): print(r)
