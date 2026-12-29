# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
rid=735104
# 本卷引用图
rows=app.db.qall("SELECT images FROM questions WHERE resource_id=? AND images<>'[]'",(rid,))
names=set()
for r in rows:
    try:
        for n in json.loads(r['images'] if hasattr(r,'keys') else r[0]): names.add(n)
    except Exception: pass
print('本卷引用图',len(names))
box=app._wmf_is_formula(rid,next(iter(names)))
hi=lo=0
dist=[]
for n in sorted(names):
    bx=app._wmf_size(rid,n)
    w,h=app._img_px(rid,n)
    if bx:
        flag = (h and h>340) or (bx[1]>24)
        if flag: hi+=1
        else: lo+=1
        dist.append((n,bx[1],h,flag))
print('wmf公式图 走D612单行档(外框≤24且位图≤340):',lo,' 应放行(位图>340或外框>24):',hi)
for n,bh,ph,fl in dist[:30]:
    print(n,'外框高',bh,'位图高',ph,'放行' if fl else '单行')
print('本卷行高中位数 _res_line_h=',app._res_line_h(rid))
