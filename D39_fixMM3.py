# -*- coding: utf-8 -*-
"""D39 错挂回填第三批。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 1858333:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题主要考查了用坐标表示位置、方向角等知识点，掌握确定具体位置的方法成为解题的关键．根据用坐标表示位置、方向角和距离确定具体位置即可解答．\n【详解】解：A．东经118°，北纬40°是用经度、纬度来确定物体的位置，故本选项符合题意；B．教室第2排，不能确定具体位置，故本选项不符合题意；C．北偏东55°没有说明距离，不能确定具体位置，故本选项不符合题意；D．学校附近，不能确定具体位置，故本选项不符合题意．故选：A．',
  code='D39-FIX-MISMATCH', detail='rid732074 9.2坐标方法的简单应用 题型一第1题; 解析整段错挂; 解析版p7读图双佐证; 答案A正确不动; 回填位置确定解析'),
 1881902:dict(answer='C', images=None, set_has=1,
  ana='【知识点】不等式的性质\n【分析】本题考查的是不等式的基本性质：不等式两边加（或减）同一个数（或式子），不等号的方向不变；不等式两边乘（或除以）同一个正数，不等号的方向不变；不等式两边乘（或除以）同一个负数，不等号的方向改变．根据不等式的性质逐一判断即可解答．\n【详解】解：A、在不等式 a>b 的两边同时加 -2，不等式仍成立，即 -2+a>-2+b，不符合题意；B、在不等式 a>b 的两边同时乘以 -2，不等号方向改变，即 -2a<-2b，不符合题意；C、在不等式 2a>2b 的两边同时除以 2，不等式仍成立，即 a>b，正确，符合题意；D、当 c=0 时，ac²=bc²，原判断错误，故本选项不符合题意；故选：C．',
  code='D39-FIX-MISMATCH', detail='rid733079 第十一章一元一次不等式 题型第3题; 解析整段错挂; 解析版p13读图双佐证; 答案C正确不动; 回填不等式性质解析'),
 1860381:dict(answer='B', images=None, set_has=1,
  ana='【解析】解：由①得 y=2x-5，再代入②，得到 3x-2(2x-5)=8，这种变形方法最为简便，故选：B．',
  code='D39-FIX-MISMATCH', detail='rid732182 5.3-5.4解二元一次方程组 题型一第1题; 解析整段错挂; 解析版p7读图双佐证; 答案空→B(由①得y=2x-5最简便); 回填代入消元法解析'),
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
    print('OLD ans:',repr(q['answer']),' NEW:',repr(fx['answer']),' images:',repr(q['images'])[:50])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm3_{ts}'); os.makedirs(bk,exist_ok=True)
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
