# -*- coding: utf-8 -*-
"""D39 错挂回填第十一批: rid731722 整卷概念族六题(一元一次方程/等式性质)。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1851311:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题考查一元一次方程的定义，理解掌握定义是解答的关键．根据一元一次方程的定义：只含有一个未知数且未知数次数为 1 的整式方程，逐一判断．\n【详解】解：A、符合定义，故正确；B、为分式方程，不是整式方程，故错误；C、未知数最高次数为 2，故错误；D、含有两个未知数，故错误；故选：A．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第1题; 解析整段错挂三元一次方程组; 解析版p18读图双佐证; 答案库内A正确; 回填一元一次方程定义辨析解析'),
 1851312:dict(answer='B', images=None, set_has=1,
  ana='【分析】本题考查了一元一次方程，根据一元一次方程的定义：只含有一个未知数，并且未知数的最高次数是 1 次的整式方程叫做一元一次方程即可判断求解，掌握一元一次方程的定义是解题的关键．\n【详解】解：A、方程 3x-5y=2 含有两个未知数，不是一元一次方程，该选项不合题意；B、方程 1/3 x=1/3-1/3 x 是一元一次方程，该选项符合题意；C、方程 2x²+9x=0 中未知数的最高次数是 2，不是一元一次方程，该选项不合题意；D、方程 7x-2=7/x 的右边不是整式，不是一元一次方程，该选项不合题意；故选：B．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第2题; 解析整段错挂三元一次方程组; 解析版p18/p19读图双佐证; 答案空→B; 回填一元一次方程定义辨析解析'),
 1851313:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题考查的是一元一次方程的定义，掌握一元一次方程的定义是解题的关键．根据一元一次方程的定义进行判定．\n【详解】解：①是二元一次方程，不符合题意；②是一元二次方程，不符合题意；③是一元一次方程，符合题意；④是分式方程，不符合题意；⑤是代数式，不是方程，不符合题意．故选：A．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第3题; 解析整段错挂二元一次方程组应用; 解析版p19读图双佐证; 答案库内A正确(1个); 回填一元一次方程个数辨析解析'),
 1851314:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题考查了一元一次方程的判断．由一元一次方程的概念可知：①含有一个未知数，②未知数的次数为 1，③整式方程，据此进行判断即可．\n【详解】解：A、选项中方程符合一元一次方程的定义，本选项符合题意；B、选项中不是等式，不是方程，本选项不符合题意；C、选项方程中未知数的次数为 2，不是一元一次方程，本选项不符合题意；D、选项中方程含有两个未知数，不是一元一次方程，本选项不符合题意．故选：A．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第4题; 解析整段错挂换元法解二元一次方程组; 解析版p19读图双佐证; 答案库内A正确; 回填一元一次方程定义辨析解析'),
 1851316:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题主要考查的是一元一次方程的定义及解绝对值方程，掌握一元一次方程的未知数的次数为 1 是解题的关键，同时关注一次项系数不为 0．依据一元一次方程的未知数的次数为 1 且系数不为零求解即可．\n【详解】解：∵(m-2)x^{|2m-3|}=6 是关于 x 的一元一次方程，∴|2m-3|=1 且 m-2≠0，∴2m-3=±1，m≠2，解得：m=1，故选：A．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第6题; 解析整段错挂二元一次方程组应用; 解析版p20读图双佐证; 答案库内A正确(m=1); 回填一元一次方程次数/系数条件解析'),
 1851319:dict(answer='D', images='[]', set_has=1,
  ana='【分析】本题考查了等式的性质，根据等式的性质逐项判断即可，解题的关键是熟记等式性质 1：等式两边加同一个数（或式子）结果仍得等式；性质 2：等式两边乘同一个数或除以一个不为零的数，结果仍得等式．\n【详解】解：A、如果 a=b，则 a+c=b+c 或 a-c=b-c，原选项变形错误，不符合题意；B、如果 x²=3x，当 x≠0 时，则 x=3（x=0 也是方程的解），原选项变形错误，不符合题意；C、如果 a=b，当 c≠0 时，则 a/c²=b/c²，原选项变形错误，不符合题意；D、如果 a/c²=b/c²，则 a=b，原选项变形正确，符合题意；故选：D．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型二第8题; 解析整段错挂二元一次方程组应用; 解析版p24读图双佐证; 答案空→D; 回填等式性质辨析解析; 剥离p61错位「三元一次方程组」题型横幅图'),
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
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'images:',repr(q['images']))
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm11_{ts}'); os.makedirs(bk,exist_ok=True)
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
