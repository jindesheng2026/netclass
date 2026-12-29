# -*- coding: utf-8 -*-
import csv, os
os.chdir(r"E:\jin\netclass\data\export")
rows=list(csv.DictReader(open("讲义段落混入题干候选_20261216.csv",encoding="utf-8-sig")))
ids={r['题id'] for r in rows}
tight=[r for r in rows if r['正文残文']=='1']
print("行",len(rows),"去重",len(ids),"定稿",len(tight),"在池",sum(int(r['在池']) for r in tight))
print("两题在内:",any(r['题id']=='1271974' for r in rows),any(r['题id']=='1272093' for r in rows))
