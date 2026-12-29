# -*- coding: utf-8 -*-
import csv, os, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r96_Ä符号处置台账_20261216.csv'),encoding='utf-8-sig')))
print('台账行数',len(rows),'列',list(rows[0].keys()))
c=collections.Counter(r['状态'] for r in rows)
print(c)
pool=[r for r in rows if r.get('pickable')=='1' and r.get('is_final')=='1']
print('在池(pickable1+final1)',len(pool))
for r in rows:
    if r['状态']=='待回源':
        print('  待回源',r['id'],'pick',r['pickable'],'final',r['is_final'],'ans',r['answer'][:10],'|',r['备注'][:20])
