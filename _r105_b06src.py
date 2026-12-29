# -*- coding: utf-8 -*-
import sqlite3, os, csv, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
p='data/export/_r105_B06分型_20261216.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
rids=sorted({r['rid'] for r in rows})
print('B06 题',len(rows),'卷',len(rids))
exist=0; miss=0; miss_dir=collections.Counter(); ext=collections.Counter(); bydisk=collections.Counter()
rid_path={}
for rid in rids:
    r=con.execute("SELECT path,ext FROM resources WHERE id=?",(rid,)).fetchone()
    if not r: miss+=1; continue
    path=r['path']; rid_path[rid]=path
    e=os.path.exists(path)
    ext[r['ext'] or os.path.splitext(path)[1]]+=1
    bydisk[os.path.splitdrive(path)[0] if ':' in path else '?']+=1
    if e: exist+=1
    else:
        miss+=1
        # 父目录是否存在
        d=os.path.dirname(path)
        miss_dir[ '父目录存在' if os.path.exists(d) else '父目录缺失' ]+=1
print('源卷存在',exist,'缺失',miss)
print('盘符',dict(bydisk))
print('扩展名',dict(ext))
print('缺失原因',dict(miss_dir))
# 抽 5 个缺失路径
n=0
for rid,path in rid_path.items():
    if not os.path.exists(path):
        print('  缺失例:',path); n+=1
        if n>=5: break
con.close()
