# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
qid=2141497
r=con.execute('select q.*,rs.path,rs.ext from questions q left join resources rs on rs.id=q.resource_id where q.id=?',(qid,)).fetchone()
if not r: print(qid,'NOT FOUND')
else:
    d=dict(r)
    for k in ('id','resource_id','seq','qtype','sub','has_answer','pickable','txt_bad','txt_reason','src_seq','is_final','ext','path'):
        print(k,'=',d.get(k))
    for k in ('stem','options','answer','analysis','images','points','kp'):
        print('---',k,'---'); print(repr(d.get(k))[:2000])
    rd=os.path.join(config.MEDIA_DIR,str(d['resource_id']))
    if os.path.isdir(rd):
        for fn in json.loads(d['images'] or '[]'):
            fp=os.path.join(rd,fn); print('   图',fn,os.path.exists(fp),os.path.getsize(fp) if os.path.exists(fp) else '-')
con.close()
