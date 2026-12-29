# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
for qid in (1868851,2136389):
    r=con.execute('select * from questions where id=?',(qid,)).fetchone()
    print('='*80)
    if not r:
        print(qid,'NOT FOUND'); continue
    d=dict(r)
    for k in ('id','resource_id','seq','qtype','sub','has_answer','opts_bad','cond_bad','cond_reason','pickable','txt_bad','txt_reason','src_seq','is_final'):
        print(k,'=',d.get(k))
    for k in ('stem','options','answer','analysis','images','points','kp'):
        v=d.get(k)
        print('---',k,'---')
        print(repr(v)[:1500])
    # 媒体目录清单
    rd=os.path.join(config.MEDIA_DIR,str(d['resource_id']))
    if os.path.isdir(rd):
        imgs=json.loads(d['images'] or '[]')
        print('--- 引用图 ---',imgs)
        for fn in imgs:
            fp=os.path.join(rd,fn)
            print('   ',fn, os.path.exists(fp), os.path.getsize(fp) if os.path.exists(fp) else '-')
    # 护栏
    for t in ('golden_truth','answers','manual_block'):
        try:
            n=con.execute('select count(*) c from %s where qid=?'%t,(qid,)).fetchone()['c']
            if n: print('护栏',t,n)
        except Exception as e: print(t,e)
con.close()
