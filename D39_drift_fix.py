# -*- coding: utf-8 -*-
"""D39 D盘路径漂移修复: 仅 UPDATE resources.path, 不改题目内容。
dry-run 默认, --apply 落盘。"""
import os, sys, csv, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
plan=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_drift_plan.csv'),encoding='utf-8-sig')))[1:]

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
todo=[]; skip=[]; conf=[]
for p in plan:
    bucket,rid,qc,ans,old,new,nhits=p
    rid=int(rid)
    r=con.execute('SELECT * FROM resources WHERE id=?',(rid,)).fetchone()
    if not r: skip.append((rid,'卷不在库')); continue
    if not os.path.exists(new): skip.append((rid,'新路径不存在')); continue
    if os.path.splitext(new)[1].lower()!=os.path.splitext(r['path'] or '')[1].lower():
        skip.append((rid,'扩展名不符')); continue
    occ=con.execute('SELECT id FROM resources WHERE path=? AND id<>?',(new,rid)).fetchone()
    if occ:
        conf.append((rid,occ['id'],old,new)); continue
    todo.append((r,old,new))
con.close()
print('待修',len(todo),'冲突跳过',len(conf),'其他跳过',len(skip))
import csv as _csv
with open(os.path.join(ROOT,'scratch','D39','D_drift_conflict.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=_csv.writer(f); w.writerow(['rid','occupied_by','old_path','new_path'])
    for c in conf: w.writerow(c)
for s in skip[:10]: print('  skip',s)
for r,old,new in todo[:5]:
    print('rid%s\n  旧:%s\n  新:%s'%(r['id'],old[-55:],new))

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39drift_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for r,old,new in todo:
    rid=r['id']
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{rid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
        (None,rid,'D39-DRIFT','PATH','D盘路径漂移: 登记路径不可读, 按同名同源副本重定位; 旧路径 '+old[-80:],'d39',ts))
    w.execute('UPDATE resources SET path=? WHERE id=?',(new,rid))
w.commit(); w.close()
print('已落盘',len(todo),'卷; 备份',bk)
