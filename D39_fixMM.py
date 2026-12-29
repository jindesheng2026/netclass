# -*- coding: utf-8 -*-
"""D39 错挂解析回填修复。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 1960524:dict(
  answer='D',
  ana='【分析】本题主要考查了整式的乘法和因式分解，根据因式分解的定义，因式分解是将多项式分解为几个整式的乘积的形式．\n甲的变形是将乘积展开为多项式，属于整式的乘法；乙的变形结果不是乘积形式，因此不是因式分解．\n【详解】解：∵因式分解需满足结果为整式的乘积，\n甲：4x³(x²+y)=4x⁵+4x³y，左边为乘积，右边为多项式，\n∴甲是整式的乘法，不是因式分解；\n乙：4x²-8x+4=4x(x-2)+4，右边为和的形式，不是乘积，\n∴乙不是因式分解．\n∴甲、乙均不是因式分解．\n故选：D．',
  code='D39-FIX-MISMATCH', detail='rid738278 4.1因式分解 题型一第1题; 解析整段错挂A/B多项式乘法综合题; 解析版p8读图双佐证甲乙原式与选项一致, 答案库内B误标→D; 回填因式分解定义判断解析'),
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
    print('='*60); print(qid,'rid',q['resource_id'],'护栏 g/a/m=',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),' NEW ans:',repr(fx['answer']))
    print('OLD ana:',repr(q['analysis'])[:160])
    print('NEW ana:',repr(fx['ana'])[:160])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d39',ts))
    w.execute('UPDATE questions SET answer=?,analysis=? WHERE id=?',(fx['answer'],fx['ana'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
