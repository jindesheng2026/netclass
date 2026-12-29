# -*- coding: utf-8 -*-
"""D542 定点坏题批次落盘。数据外置 fix_data.json。dry-run 默认，--apply 落盘。"""
import os, sys, sqlite3, json, datetime, shutil
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX=json.load(open('scratch/D542/fix_data.json',encoding='utf-8'))

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('SELECT * FROM questions WHERE id=?',(int(qid),)).fetchone()
    if not q: print(qid,'不在库'); continue
    g=con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or int(qid) in EX
    print('='*64); print(qid,'rid',q['resource_id'],'护栏 g/a/m=',g,a,m,'->',('跳过' if guard else '可修'))
    if guard: continue
    for f in ('stem','answer','analysis'):
        if f in fx:
            print(f'  OLD {f}:',repr(q[f])[:100]); print(f'  NEW {f}:',repr(fx[f])[:100])
    if 'options' in fx:
        print('  OLD options:',q['options']); print('  NEW options:',fx['options'])
    rows.append((q,fx))
con.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd542_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    if 'fig_replace' in fx:
        rid_s,fn,src=fx['fig_replace']
        dst=os.path.join(config.DATA_DIR,'media',rid_s,fn)
        shutil.copy2(dst, os.path.join(bk,f'{qid}_{fn}'))
        shutil.copy2(src, dst)
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d542',ts))
    sets=[]; params=[]
    for f in ('stem','answer','analysis'):
        if f in fx: sets.append(f'{f}=?'); params.append(fx[f])
    if 'options' in fx:
        sets.append('options=?'); params.append(json.dumps(fx['options'],ensure_ascii=False))
    if sets:
        params.append(qid)
        w.execute(f"UPDATE questions SET {', '.join(sets)} WHERE id=?",tuple(params))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
