# -*- coding: utf-8 -*-
"""D39 错挂回填第七批。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1947138:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题考查解二元一次方程组的方法，掌握代入消元法和加减消元法的正确运用，通过变形方程进行消元求解是解题的关键．根据解二元一次方程组的代入消元法和加减消元法的思路，对每个选项进行分析，判断其解法是否正确．\n【详解】解：A、由① x+3y=5，应变形为 x=5-3y，而不是 x=5+3y，所以该解法错误，符合题意；B、由② 2x+3y=7，变形为 3y=7-2x，代入①，是正确的代入消元法，不符合题意；C、用②-①，可得(2x+3y)-(x+3y)=7-5，即 x=2，消去了 y，是正确的加减消元法，不符合题意；D、①×2 得 2x+6y=10，再减② 2x+3y=7，可得(2x+6y)-(2x+3y)=10-7，即 3y=3，消去了 x，是正确的加减消元法，不符合题意．故选：A．',
  code='D39-FIX-MISMATCH', detail='rid737681 5.2方程组解法 题型三第11题; 解析整段错挂; 解析版p15题干/p16解析读图双佐证; 答案空→A(①应变形x=5-3y,A写成5+3y错误); 回填消元法辨析解析'),
 1947139:dict(answer='A', images=None, set_has=1,
  ana='【分析】方程组利用代入消元法求出解即可．\n【详解】解：解方程组 {y=7-2x①, x-2y=-1②} 时，直接将①代入②得到 x 的值，进而得到 y 的值．因此较为简单的方法是代入法．故选：A．\n【点睛】此题考查解二元一次方程组，利用了消元的思想，消元的方法有：代入消元法与加减消元法．',
  code='D39-FIX-MISMATCH', detail='rid737681 5.2方程组解法 题型三第12题; 解析整段错挂; 解析版p16读图双佐证; 答案空→A(代入消元法最简便); 回填消元方法选择解析'),
}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'护栏',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'images:',repr(q['images'])[:50])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm7_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d39',ts))
    if fx['images'] is None:
        w.execute('UPDATE questions SET answer=?,analysis=?,has_answer=? WHERE id=?',(fx['answer'],fx['ana'],fx['set_has'],qid))
    else:
        w.execute('UPDATE questions SET answer=?,analysis=?,images=?,has_answer=? WHERE id=?',(fx['answer'],fx['ana'],fx['images'],fx['set_has'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
