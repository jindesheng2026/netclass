# -*- coding: utf-8 -*-
import csv, os, sqlite3, random
EXP=r"E:\jin\netclass\data\export"
det=os.path.join(EXP,"_r105_G7病害明细_20261216.csv")
rows=list(csv.DictReader(open(det,encoding="utf-8-sig")))
pool=[r for r in rows if r["在池"]=="是"]
from collections import defaultdict
by=defaultdict(list)
for r in pool: by[r["桶码"]].append(r)

DB=os.path.join(r"E:\jin\netclass","data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

for b in ["B04_水印广告","B06_乱码残文","B15_解析句级重复","B08_选项重复","B16_答案整图"]:
    lst=by.get(b,[])
    print("\n"+"="*100)
    print(b,"在池",len(lst))
    random.seed(7)
    for r in random.sample(lst,min(5,len(lst))):
        q=cur.execute("SELECT stem,options,answer,analysis,qtype FROM questions WHERE id=?",(r["题目id"],)).fetchone()
        print(f"\n#{r['题目id']} rid={r['资源id']} {q['qtype']}")
        print("  题干:",(q['stem'] or '')[:120].replace('\n',' '))
        if q['options']: print("  选项:",q['options'][:100])
        print("  答案:",(q['answer'] or '')[:60].replace('\n',' '))
        print("  解析:",(q['analysis'] or '')[:100].replace('\n',' '))
con.close()
