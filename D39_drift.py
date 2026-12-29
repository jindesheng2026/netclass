# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
miss=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_dlock_missing.csv'),encoding='utf-8-sig')))[1:]
# 抽前5道, 按 basename 在 D:\资料库 递归搜
base=r'D:\资料库'
def search(fn):
    stem=fn.rsplit('\\',1)[-1]
    name=os.path.splitext(stem)[0]
    hits=[]
    for dp,_,fns in os.walk(base):
        for f in fns:
            if os.path.splitext(f)[0]==name:
                hits.append(os.path.join(dp,f))
    return hits
for rid,path,c,ans in miss[:5]:
    fn=path.rsplit('\\',1)[-1]
    h=search(path)
    print(rid,'题',c,'| 命中',len(h),'|',fn[:40])
    for x in h[:3]: print('    ->',x)
con.close()
