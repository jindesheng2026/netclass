# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
CAN=[1482665,1482719,1482741,1483000,1857022,1879457,1881139,1881144,1881899,1956964,
 1947038,1947007,2090702,2127105,2135522,2148023,2148040]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in CAN:
    q=con.execute("SELECT q.id,q.resource_id,r.path,r.name,q.seq,q.qtype,q.answer,q.options,q.stem,q.analysis,q.images FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    if not q: print('缺失',qid); continue
    opt=json.loads(q['options']) if q['options'] else []
    im=json.loads(q['images']) if q['images'] else []
    print('='*72)
    print(f"qid {qid} rid {q['resource_id']} seq {q['seq']} {q['qtype']} ans={q['answer']!r} imgs={len(im)}")
    print('源:',q['name'])
    print('路径存在:',os.path.exists(q['path'] or ''))
    print('选项:',[o[:40] for o in opt])
    print('题干:',(q['stem'] or '')[:120])
con.close()
