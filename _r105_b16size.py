# -*- coding: utf-8 -*-
import csv, os, sqlite3
EXP=r'E:\jin\netclass\data\export'; MEDIA=r'E:\jin\netclass\data\media'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_B16复核_20261216.csv'),encoding='utf-8-sig')) if r['在池']=='是' and r['判定']=='图承载可留']
print('图承载可留',len(rows))
import collections
print('年级',collections.Counter(r['年级'] for r in rows))
small=0; zero=0
for r in rows[:20]:
    p=os.path.join(MEDIA,r['资源id'],r['图片文件'])
    sz=os.path.getsize(p) if os.path.exists(p) else -1
    if sz<500: small+=1
    if sz==0: zero+=1
    print(f"#{r['题目id']} {r['年级']} {r['题型']} {sz}B 图={r['图片文件']} 题干={r['题干摘要'][:28]}")
# 全量统计尺寸
sizes=[]
for r in rows:
    p=os.path.join(MEDIA,r['资源id'],r['图片文件'])
    sizes.append(os.path.getsize(p) if os.path.exists(p) else -1)
print('缺失',sum(1 for s in sizes if s<0),' 0字节',sum(1 for s in sizes if s==0),' <500B',sum(1 for s in sizes if 0<s<500),' 最小',min(sizes),' 中位',sorted(sizes)[len(sizes)//2])
