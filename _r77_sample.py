# -*- coding: utf-8 -*-
import csv, os, random, sqlite3
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for name,tag in (("解析缺分析解答候选_20261216.csv","A"),("答案等价副本候选_20261216.csv","B")):
    rows=list(csv.DictReader(open(rf"data\export\{name}",encoding="utf-8-sig")))
    random.seed(3)
    print("="*30,tag,len(rows))
    for x in random.sample(rows,8):
        q=c.execute("SELECT answer,analysis,stem FROM questions WHERE id=?",(x['题id'],)).fetchone()
        print(f"#{x['题id']} 池{x['在池']} {x['题型']}")
        if tag=="B": print("  答案:",(q['answer'] or '')[:60])
        else: print("  解析:",(q['analysis'] or '')[:50].replace("\n"," "))
c.close()
