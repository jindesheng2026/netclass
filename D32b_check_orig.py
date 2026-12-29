# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, app
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for qid in (1258484,):
    r=db.execute("SELECT id,resource_id,stem,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: print(qid,'not found'); continue
    rid=r['resource_id']; print('qid',qid,'rid',rid)
    names=set()
    try:
        for n in json.loads(r['images']): names.add(n)
    except: pass
    for n in sorted(names):
        bx=app._wmf_size(rid,n); pw,ph=app._img_px(rid,n)
        if bx:
            e612=min(3.2,max(0.85,bx[1]*0.0483))
            eNew=min(3.2,max(1.0,bx[1]/15.0))
            print(n,'外框高',bx[1],'位图',ph,'D612 %.2f'%e612,'新口径 %.2f'%eNew)
db.close()
