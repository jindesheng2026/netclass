# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
qid=1858333
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
print('护栏',g,a,m,'OLD images',q['images'])
if g+a+m>0: sys.exit('护栏跳过')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm3b_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,q['resource_id'],'D39-FIX-MISMATCH',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
  (qid,q['resource_id'],'D39-FIX-MISMATCH','FIX','剥离p19/p20三张错位综合几何图(平行四边形ABCD+M/N/E),本题p7位置确定选择题纯文字,images清空','d39',ts))
w.execute('UPDATE questions SET images=? WHERE id=?',('[]',qid))
w.commit(); w.close(); print('已清空',qid,'备份',bk)
