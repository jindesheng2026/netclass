# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D28\D28_pure候选.csv',encoding='utf-8-sig')))
stem=[r for r in rows if r['field']=='stem' and r['pickable']=='1']
print('在池 stem pure',len(stem))
for r in stem:
    print(f"#{r['qid']} rid{r['rid']} {r['qtype']}  ({r['seg']}) => ({r['fixed']})")
