# -*- coding: utf-8 -*-
"""D38 第三批修复: 1873941 答案(1)方程组解值回源补全(x=-3/4,y=-2),去花括号拍平乱码。题干式子在清晰图内不动。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('select * from questions where id=1873941').fetchone()
g=con.execute('select count(*) c from golden_truth where qid=?',(q['id'],)).fetchone()['c']
a=con.execute('select count(*) c from answers where question_id=?',(q['id'],)).fetchone()['c']
m=con.execute('select count(*) c from manual_block where qid=?',(q['id'],)).fetchone()['c']
print('护栏 g/a/m=',g,a,m,'EX=',q['id'] in EX)
ans_new='（1）x=-3/4，y=-2；（2）(x+3)²(x-3)²'
print('OLD ans:',repr(q['answer']))
print('NEW ans:',repr(ans_new))
con.close()
if g+a+m>0 or q['id'] in EX:
    print('护栏跳过, 不落盘'); sys.exit(0)
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd38fix3_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
qid=q['id']; rid=q['resource_id']
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D38-FIX-SOL',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (qid,rid,'D38-FIX-SOL','FIX','答案(1)方程组解值回源补全x=-3/4,y=-2(PDF答案+详解双佐证);去花括号拍平乱码;题干式子在清晰图内不动','d38',ts))
w.execute('UPDATE questions SET answer=? WHERE id=?',(ans_new,qid))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
print('已落盘',qid,'备份',bk)
w.close()
