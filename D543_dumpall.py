# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
QIDS=[1946723,1912396,1779349,1924191]
for qid in QIDS:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: print(qid,'不在库'); continue
    g=con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    print('='*70)
    print(qid,'rid',q['resource_id'],'qtype',q['qtype'],'has_answer',q['has_answer'],'护栏',g,a,m)
    print('STEM:',repr(q['stem']))
    print('OPTIONS:',q['options'])
    print('ANSWER:',repr(q['answer']))
    print('ANALYSIS:',repr(q['analysis'])[:400])
    print('IMAGES:',q['images'])
    # 图片文件存在性/体积
    try:
        imgs=json.loads(q['images']) if q['images'] else []
        for im in imgs:
            fn=os.path.basename(im) if isinstance(im,str) else im
            fp=os.path.join(config.DATA_DIR,'media',str(q['resource_id']),fn)
            print('  图',fn,'存在' if os.path.exists(fp) else '缺失', os.path.getsize(fp) if os.path.exists(fp) else '')
    except Exception as e: print('  图解析异常',e)
con.close()
