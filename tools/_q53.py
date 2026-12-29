import sqlite3, csv
ids=set(int(r['资源id']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\未标科目_出池卷清单_20261205.csv', encoding='utf-8-sig')))
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
for subj in ('生物','地理','历史','英语','物理','化学','道法','科学'):
    rows=[r for r in cur.execute("select id,name,subject from resources where subject=?", (subj,)) if r[0] in ids]
    if not rows: continue
    print('==', subj, len(rows))
    for rid,name,_ in rows: 
        n=cur.execute("select count(*) from questions where resource_id=?",(rid,)).fetchone()[0]
        print('   ', rid, '|', (name or '')[:46], '|', n)
