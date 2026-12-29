# -*- coding: utf-8 -*-
"""定点: 清除上一批 FIX 有意剥离后 analysis 文本残留的 IMG 标签。dry-run, --apply 落盘。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX={
 1916510:dict(rid=736284,fn='p736284_p2_1.png',
   detail='上一批OPTIMG已将错挂解析整段图p2_1从images剥离; analysis尾部残留IMG标签一并清除, 文字解析完整'),
 2185186:dict(rid=734506,fn='p734506_p37_1.png',
   detail='上一批OPTIMG已将错挂解析续图p37_1从images剥离; analysis尾部残留IMG标签一并清除, 文字解析完整, 题干图p36_3保留'),
}
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
plan=[]
for qid,fx in FIX.items():
    r=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not r: print(qid,'MISSING'); continue
    ana=r['analysis'] or ''
    new=ana.replace(f'【IMG:{fx["fn"]}】','')
    new=re.sub(r'\n\s*\n+','\n',new).strip()
    print('='*50,f"#%d rid%s"%(qid,fx['rid']))
    print(' OLD:',repr(ana[-60:])); print(' NEW:',repr(new[-60:]))
    plan.append((r,fx,new))
con.close()
if not APPLY: print('\n[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd548_resid_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
rids=set()
for r,fx,new in plan:
    qid=r['id']; rid=r['resource_id']; rids.add(rid)
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D548-RESID',r['qtype'],r['has_answer'],r['stem'],r['options'],r['answer'],r['analysis'],r['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D548-RESID','FIX',fx['detail'],'d548',ts))
    w.execute('UPDATE questions SET analysis=? WHERE id=?',(new,qid))
    print('已清',qid)
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit(); w.close(); print('备份',bk)
