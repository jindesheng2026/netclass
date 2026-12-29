# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
byrid=collections.defaultdict(list)
for r in rows: byrid[r['资源id']].append(r)
top=sorted(byrid.items(),key=lambda kv:-len(kv[1]))
print('回源卷数',len(byrid),' 题',len(rows))
print('\n高频卷 ≥8 题:')
for rid,rs in top:
    if len(rs)<8: break
    g=rs[0]['年级']; sub=rs[0]['学科']; name=rs[0]['源卷名']
    bk=collections.Counter(x['桶'] for x in rs)
    print(f"rid{rid} {g}{sub} {len(rs)}题 {dict(bk)} {name[:30]}")
print('\n题量分段: ≥15:',sum(1 for _,r in top if len(r)>=15),' 8-14:',sum(1 for _,r in top if 8<=len(r)<15),' 3-7:',sum(1 for _,r in top if 3<=len(r)<8),' 1-2:',sum(1 for _,r in top if len(r)<3))
