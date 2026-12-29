import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.name, r.path, coalesce(r.grade,''), coalesce(r.category,''), count(q.id),
 sum(case when q.has_answer=1 then 1 else 0 end)
 from resources r join questions q on q.resource_id=r.id
 where coalesce(trim(r.subject),'')='' group by r.id order by 6 desc""").fetchall()
out=r'E:\jin\netclass\data\export\未标科目_剩余待人工_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['资源id','卷名','路径','年级','类别','题目数','有答案数']); w.writerows(rows)
print('剩', len(rows), '卷', sum(r[5] for r in rows), '题 ->', out)
for r in rows[:10]: print('   ', r[0], '|', (r[1] or '')[:44], '|', r[5])
