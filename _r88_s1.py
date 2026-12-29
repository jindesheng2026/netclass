# -*- coding: utf-8 -*-
import csv, collections
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_r88_scan_tail.csv",encoding="utf-8-sig")))
print("total",len(rows),"在池",sum(r['inpool']=='1' for r in rows))
print("词",collections.Counter(r['tail'] for r in rows))
print("qtype",collections.Counter(r['qtype'] for r in rows))
for r in rows[:25]:
    print(r['id'],r['qtype'],"pk",r['pk'],"fin",r['fin'],"|",r['tail'],"|",r['stem'][:46])
