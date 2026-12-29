# -*- coding: utf-8 -*-
import csv, collections
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_r87_scan_B_raw.csv",encoding="utf-8-sig")))
print("total",len(rows))
print("qtype",collections.Counter(r['qtype'] for r in rows))
print("pk=1",sum(r['pk']=='1' for r in rows),"ha=1",sum(r['ha']=='1' for r in rows))
for r in rows[:30]:
    print(r['id'],r['qtype'],"pk",r['pk'],"|",r['pre'],"|",r['stem'][:48])
