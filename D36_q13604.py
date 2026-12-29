# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT * FROM questions WHERE id=13604").fetchone()
if not q:
    print('未找到 #13604'); db.close(); sys.exit()
for k in ('id','resource_id','qtype','sub','has_answer','pickable','txt_bad','txt_reason','cond_bad','cond_reason'):
    print(k,'=',q[k])
print('--- stem ---'); print(repr(q['stem']))
print('--- options ---'); print(repr(q['options']))
print('--- answer ---'); print(repr(q['answer']))
print('--- analysis ---'); print(repr(q['analysis']))
print('--- images ---'); print(repr(q['images']))
r=db.execute("SELECT * FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
print('--- resource ---'); print('name=',r['name'],'ext=',r['ext'],'path=',r['path'])
# 图片磁盘
imgdir=os.path.join(config.DATA_DIR,'media',str(q['resource_id']))
print('imgdir',imgdir,'exists',os.path.isdir(imgdir))
if os.path.isdir(imgdir):
    for f in sorted(os.listdir(imgdir)):
        fp=os.path.join(imgdir,f)
        print('  ',f,os.path.getsize(fp),'bytes')
db.close()
