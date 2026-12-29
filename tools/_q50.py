import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.name, r.path, coalesce(r.grade,''), coalesce(r.category,''), count(q.id)
 from resources r join questions q on q.resource_id=r.id
 where coalesce(trim(r.subject),'')='' group by r.id order by 6 desc""").fetchall()
print('仍空科目卷', len(rows), '题', sum(r[5] for r in rows))
for r in rows[:15]: print('  ', r[0], '|', (r[1] or '')[:40], '|', r[3], r[4], r[5])
out=r'E:\jin\netclass\data\export\未标科目_剩余待判_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['资源id','卷名','路径','年级','类别','题目数']); w.writerows(rows)
print('->', out)
