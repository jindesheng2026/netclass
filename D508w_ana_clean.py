# -*- coding: utf-8 -*-
import os,sqlite3,re,json,datetime,gc,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
qid=1291578; rid=27548
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
q=con.execute('SELECT *,analysis AS an FROM questions WHERE id=?',(qid,)).fetchone()
ana=q['analysis']
# 去掉【点评】之后的错位碎片
idx=ana.rfind('【点评】')
clean=ana[:idx] if idx>=0 else ana
# 取点评整句到末尾
m=re.search(r'【点评】[^\n]*',ana)
clean=(ana[:idx]+m.group(0)) if m else clean
clean=clean.strip()
print('OLD TAIL:',repr(ana[-40:]))
print('NEW TAIL:',repr(clean[-40:]))
con.close(); gc.collect()
if not APPLY: sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd508w_{ts}'); os.makedirs(bk,exist_ok=True)
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w=sqlite3.connect(config.DB_PATH,timeout=300)
w.execute("INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
  (qid,rid,'D508W-ANA-CLEAN',q['qtype'],1,q['stem'],None,q['answer'],q['analysis'],q['images'],ts))
w.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
  (qid,rid,'D508W-ANA-CLEAN','FIX','清理解析尾部错位重复碎片(x元/解得x=5)','d36',ts))
w.execute('UPDATE questions SET analysis=? WHERE id=?',(clean,qid))
w.commit(); w.close(); print('已清理',qid,'备份',bk)
