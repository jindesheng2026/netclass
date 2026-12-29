# -*- coding: utf-8 -*-
"""定点: #341306 analysis 尾部整卷揉入段剥离, 保留主体解析止于首个故选A。dry-run, --apply 落盘。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
qid=341306
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
ana=r['analysis'] or ''
# 主体止于首个"故选X。"
m=re.search(r'故选[：:]\s*[A-D]。?',ana)
cut=ana.find('2019荆门市')
new=ana[:cut].rstrip() if cut>0 else ana
print('OLD 长',len(ana),'NEW 长',len(new))
print('NEW 尾:',repr(new[-80:]))
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd548_mix_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,r['resource_id'],'D548-MIX',r['qtype'],r['has_answer'],r['stem'],r['options'],r['answer'],r['analysis'],r['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (qid,r['resource_id'],'D548-MIX','FIX','解析尾部整卷揉入多道成语选择题; 主体止于故选A, 剥离揉入段; answer=A与主体一致','d548',ts))
w.execute('UPDATE questions SET analysis=? WHERE id=?',(new,qid))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(r['resource_id'],r['resource_id'],r['resource_id']))
w.commit(); w.close(); print('备份',bk)
