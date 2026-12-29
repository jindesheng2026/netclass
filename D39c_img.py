# -*- coding: utf-8 -*-
"""D39c 补: 2129415/2124430 错挂题型横幅图剥离。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
QIDS=[2129415,2124430]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid in QIDS:
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=g+a+m>0
    print(qid,'护栏',g,a,m,'imgs',json.loads(q['images']) if q['images'] else [])
    if not guard: rows.append(q)
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39c_img_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D39-FIX-MISMATCH',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D39-FIX-MISMATCH','FIX','剥离错挂题型横幅图(p5-p9); 本题为因式分解求值填空, 题干纯文本无图','d39',ts))
    w.execute('UPDATE questions SET images=? WHERE id=?',('[]',qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已剥离图',qid)
w.commit(); w.close(); print('备份',bk)
