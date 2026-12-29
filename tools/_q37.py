import sys, os, sqlite3, csv
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
ids=set(r['题目id'] for r in csv.DictReader(open(r'E:\jin\netclass\data\export\题库质检_全量缺陷清单_20261205.csv', encoding='utf-8-sig')))
print('去重命中题目', len(ids))
print('池内', cur.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('池内带答案', cur.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
for r in cur.execute("""select coalesce(nullif(r.subject,''),'未标'), count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by 1 order by 2 desc"""):
    print('  ', r)
print('cond_bad', cur.execute("select count(*) from questions where cond_bad=1").fetchone()[0])
