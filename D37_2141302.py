# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
def guard(qid):
    out=[]
    for t,col in (('golden_truth','qid'),('answers','question_id'),('manual_block','qid')):
        try:
            n=con.execute('select count(*) c from %s where %s=?'%(t,col),(qid,)).fetchone()['c']
            if n: out.append((t,n))
        except Exception as e: out.append((t,'ERR %s'%e))
    return out
for qid in (2141302,):
    r=con.execute('select * from questions where id=?',(qid,)).fetchone()
    print('='*80)
    if not r: print(qid,'NOT FOUND'); continue
    d=dict(r)
    for k in ('id','resource_id','seq','qtype','sub','has_answer','pickable','txt_bad','txt_reason','src_seq','is_final'):
        print(k,'=',d.get(k))
    for k in ('stem','options','answer','analysis','images','points','kp'):
        print('---',k,'---'); print(repr(d.get(k))[:1500])
    print('护栏',guard(qid))
    rd=os.path.join(config.MEDIA_DIR,str(d['resource_id']))
    if os.path.isdir(rd):
        for fn in json.loads(d['images'] or '[]'):
            fp=os.path.join(rd,fn); print('   图',fn,os.path.exists(fp),os.path.getsize(fp) if os.path.exists(fp) else '-')
con.close()

# 看 1868851 两图
from PIL import Image
d=os.path.join(config.MEDIA_DIR,'732487')
for fn in ('p732487_p36_4.png','p732487_p37_4.png'):
    fp=os.path.join(d,fn)
    if os.path.exists(fp):
        im=Image.open(fp); print(fn,im.size,im.mode)
