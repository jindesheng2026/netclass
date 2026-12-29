# -*- coding: utf-8 -*-
"""D39 定点: 1872655 指数上标塌陷 + 解析整段错挂他题。
回源翼教6.1解析版p5题型一4题双佐证。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 1872655:dict(
  stem='已知方程：x^(n-2)+y=3为二元一次方程，则 n 的值为__________．',
  ana='此题考查了二元一次方程的定义，熟练掌握二元一次方程的定义是解本题的关键．利用二元一次方程的定义判断即可．\n解：因为方程 x^(n-2)+y=3 为二元一次方程，\n所以 n-2=1，\n解得 n=3．\n故答案为：3．',
  code='D39-FIX-EXP',
  detail='题干指数上标 n-2 塌陷为 xn-2 已还原; 解析整段错挂他题(|m|^{n-2},m=-1,n=1/2)已剥离, 按翼教6.1解析版p5本题分析/详解还原; 答案 3 核对正确不动'),
}

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print(qid,'不在库'); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60)
    print(qid,'rid',q['resource_id'],'护栏 g/a/m=',g,a,m,'EX',qid in EX,'->',('跳过' if guard else '可修'))
    print('OLD stem:',repr(q['stem']))
    print('NEW stem:',repr(fx['stem']))
    print('OLD ana:',repr(q['analysis']))
    print('NEW ana:',repr(fx['ana']))
    print('answer(不动):',repr(q['answer']))
    if not guard: rows.append((q,fx))
con.close()

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39exp_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d39',ts))
    w.execute('UPDATE questions SET stem=?,analysis=? WHERE id=?',(fx['stem'],fx['ana'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close()
print('备份',bk)
