import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    rows = c.execute("""select r.id,r.name,r.grade,r.question_count,
               (select avg(length(q.stem)) from questions q where q.resource_id=r.id),
               (select max(length(q.stem)) from questions q where q.resource_id=r.id),
               r.text_len
        from resources r where r.subject like '%数学%' and r.parse_status='parsed'
        and r.question_count between 5 and 30
        and (select avg(length(q.stem)) from questions q where q.resource_id=r.id) >= 250
        order by (select avg(length(q.stem)) from questions q where q.resource_id=r.id) desc""").fetchall()
p=r'E:\jin\netclass\data\export\疑似整卷合并_候选_20261213.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['rid','name','grade','库题数','平均题干长','最长题干','text_len'])
    for r in rows: w.writerow([r[0],(r[1] or '')[:60],r[2],r[3],round(r[4] or 0),r[5],r[6]])
print('候选', len(rows), '->', p)
for r in rows[:5]:
    print('  rid=%s %s 题%s 均长%.0f 最长%s' % (r[0],(r[1] or '')[:26],r[3],r[4] or 0,r[5]))
