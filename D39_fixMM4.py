# -*- coding: utf-8 -*-
"""D39 错挂回填第四批。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1857021:dict(answer='C', images='[]', set_has=1,
  ana='【知识点】不等式的定义\n【分析】本题考查了不等式的定义，熟练掌握不等式的定义是解题的关键．根据不等式的定义判断作答即可．\n【详解】解：由题意知，-3<-2、2x+7y≤0、x+2<5 是不等式，故符合要求；x=3 是等式，x²+4y² 是整式，故不符合要求；故选：C．',
  code='D39-FIX-MISMATCH', detail='rid732020 题型一不等式定义 巩固训练第2题; 解析整段错挂; 解析版p13题干/p14解析读图双佐证; 答案空→C(3个); 回填不等式定义解析'),
 1947090:dict(answer='B', images='[]', set_has=1,
  ana='【知识点】二次根式有意义的条件\n【分析】本题考查二次根式有意义的条件，根据二次根式的性质，被开方数必须非负，且等式两边相等需满足各自根号下的表达式均非负，据此求解．\n【详解】由题意，得 {m+2≥0, 2-m≥0}，解得：-2≤m≤2，故选：B．',
  code='D39-FIX-MISMATCH', detail='rid737665 题型一二次根式有意义条件 第3题; 解析整段错挂; 解析版p17/p18读图双佐证; 答案B正确不动; 剥离p70错位综合几何图(A1~A6直角三角形序列),images清空; 回填根式条件解析'),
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
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm4_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d39',ts))
    w.execute('UPDATE questions SET answer=?,analysis=?,images=?,has_answer=? WHERE id=?',(fx['answer'],fx['ana'],fx['images'],fx['set_has'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
