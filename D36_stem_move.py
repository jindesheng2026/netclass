# -*- coding: utf-8 -*-
"""D36 详解段剥离: stem 内"思路分析/名师详解"段挪 analysis, 题干尾部题图 IMG 留 stem。"""
import os, sys, sqlite3, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
IDS=[153051,153193,153200,153597,1571924,1571509,1571549,1571615]
IMG=re.compile(r'【IMG:([^\]]*)】')
SPLIT=re.compile(r'思路分析[:：]')
# 显式: 题干尾部需保留的规律/几何题图(其余详解算式图随 analysis)
KEEP_STEM_IMG={153200:['p44665_017.png']}

con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row; con.execute('PRAGMA query_only=1')
rows=[]
for qid in IDS:
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    stem=q['stem'] or ''
    mt=SPLIT.search(stem)
    if not mt: print(qid,'无详解段'); continue
    head=stem[:mt.start()].rstrip(' \n\r\t')
    tail=stem[mt.start():].strip()
    keep=KEEP_STEM_IMG.get(qid,[])
    trailing=[]
    for kf in keep:
        tag=f'【IMG:{kf}】'
        if tag in tail:
            trailing.append(tag); tail=tail.replace(tag,'')
    new_head=head+(' '+' '.join(trailing) if trailing else '')
    new_ana=tail.strip()
    print('='*70)
    print(qid,'rid',q['resource_id'],'护栏',g,a,m,'留图',trailing)
    print('  NEW STEM:',new_head)
    print('  NEW ANA :',new_ana[:120])
    if not guard: rows.append((q,new_head,new_ana))
con.close()
import gc; gc.collect()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd36stem_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
print('query_only=',w.execute('PRAGMA query_only').fetchone()[0])
for q,nh,na in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D36-STEM-MOVE',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D36-STEM-MOVE','FIX','stem内思路分析/名师详解段剥离挪analysis, 题干规律图留stem','d36',ts))
    w.execute('UPDATE questions SET stem=?,analysis=? WHERE id=?',(nh,na,qid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
