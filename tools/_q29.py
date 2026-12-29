import sys, os, sqlite3, json
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
print('题目总数', cur.execute("select count(*) from questions").fetchone()[0])
print('池内', cur.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('池内带答案', cur.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
print('卷数', cur.execute("select count(*) from resources").fetchone()[0])
for r in cur.execute("""select coalesce(nullif(r.subject,''),'未标'), count(*), sum(q.has_answer)
 from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by 1 order by 2 desc"""):
    print('  %s %d 题 / %s 答' % r)
