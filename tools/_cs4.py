import csv, re, sqlite3
p=r'E:\jin\netclass\data\export\题干污染清洗_明细_20261205.csv'
rows=list(csv.reader(open(p,encoding='utf-8-sig')))[1:]
tgt=[int(r[0]) for r in rows if re.match(r'^\s*(能用|了解|理解|掌握|经历|体会|探索|知道)', r[6])]
print('标 cond_bad 的', len(tgt))
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
n=0
for qid in tgt:
    cur.execute("update questions set cond_bad=1, cond_reason='R22 题干为讲义目标/结构段，截断后不成题' where id=?", (qid,))
    n+=1
c.commit(); print('已标', n)
