# -*- coding: utf-8 -*-
"""D39b rid731722 卷内同族第二批: 概念/填空/方程组同解六题回源对齐。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1851315:dict(answer='B', images=None, set_has=1,
  ana='【分析】本题考查了一元一次方程的定义，含有一个未知数，并且含有未知数的项的次数都是 1 的整式方程叫做一元一次方程．根据一元一次方程的定义即可得到 a-1≠0，2b-1=1，进行计算即可得到答案．\n【详解】解：∵关于 x 的方程 (a-1)x^{2b-1}+3=0 是一元一次方程，∴a-1≠0，2b-1=1，∴a≠1，b=1，故选：B．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第5题; 解析错挂文房四宝方程组+不等式组; 解析版p20读图双佐证; 答案空→B(a≠1,b=1); 回填一元一次方程次数/系数条件辨析解析'),
 1851317:dict(answer='1', images=None, set_has=1,
  ana='【分析】此题考查了一元一次方程的概念，解题的关键是掌握一元一次方程的概念，只含有一个未知数且未知数最高次数为 1 的整式方程．根据一元一次方程的概念，可得 m-3≠0 且 |m-2|=1，求解即可．\n【详解】解：由题意可得 m-3≠0 且 |m-2|=1，由 m-3≠0 可得 m≠3，由 |m-2|=1 可得 m=1 或 m=3，综上：m=1，故答案为：1．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型一第7题(填空); 答案/解析错挂客轮流水行船+工人生产; 解析版p20读图双佐证; 答案客轮串→1(m=1); 回填一元一次方程次数/系数条件解析'),
 1851318:dict(answer='B', images=None, set_has=1,
  ana='【分析】此题主要考查等式的性质，解题的关键是熟知移项的特点．根据等式的基本性质：等式两边同时加上或减去同一个数或同一个整式，等式两边仍相等；等式两边同时乘以或除以一个不为 0 的数，等式两边仍相等．作相应变形进而判断．\n【详解】解：A、根据等式的性质 1，等式 x-1=3 两边都加 1，可得 x=4，原变形正确，故此选项不符合题意；B、根据等式的性质 1，等式 -x-1=x 两边都加上 2x，可得 x-1=3x，原变形错误，故此选项符合题意；C、等式 x-3=y-3 两边都加上 3，得 x=y，再减去 y，可得 x-y=0，原变形正确，故此选项不符合题意；D、等式 3x+4=2x 两边都减去 4，得 3x=2x-4，再减去 2x，可得 3x-2x=-4，原变形正确，故此选项不符合题意；故选：B．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型二第7题; 解析错挂客轮流水行船; 解析版p24读图双佐证; 答案D误标→B; 回填等式变形辨析解析'),
 1851320:dict(answer='-5，等式的基本性质 1', images=None, set_has=1,
  ana='【分析】本题考查了等式的基本性质，根据等式的基本性质 1，左右两边同时加上或者减去同一个数，等式仍然成立，进行填空即可．\n【详解】解：∵2x+5=6，∴2x+5-5=6-5，∴2x=6-5，故答案为：-5，等式的基本性质 1．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型二第9题(填空); 答案/解析错挂方程组解相同求a,b; 解析版p25读图双佐证; 答案1误标→-5(等式基本性质1); 回填等式性质移项填空解析'),
 1851322:dict(answer='(1) a=1，b=-3；(2) 1', images=None, set_has=1,
  ana='【分析】此题考查同解方程组问题，以及代数式求值，解题关键是根据两个方程组的解相同，可列出新的方程组求解，再把 x 和 y 的值代入求出 a 和 b 的值．（1）因为两个方程组有相同的解，故只需把两个方程组中不含字母系数的方程和含有字母系数的方程分别组成方程组，求出未知数的值，再代入另一组方程组即可；（2）根据（1）的结论代入代数式求值即可．\n【详解】（1）解：由题意得：{2x+5y=-6，3x-5y=16}，解得：{x=2，y=-2}，将{x=2，y=-2}代入{ax-by=-4，bx+ay=-8}，得：{2a+2b=-4，2b-2a=-8}，解得：{a=1，b=-3}；（2）解：∵{a=1，b=-3}，∴(2a+b)^2024=(2×1-3)^2024=(-1)^2024=1．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型六第10题(同解方程组); 答案/解析错挂一元一次方程概念例题; 解析版p52-p53读图双佐证; 答案-1误标→(1)a=1,b=-3;(2)1; 回填同解方程组+代数式求值解析; 题干缺不含系数两方程属D10题干塌陷另立'),
 2173895:dict(answer='(6-x)/2', images='[]', set_has=1,
  ana='【分析】本题考查了等式的性质，根据等式的性质运算即可，掌握等式的性质是解题的关键．\n【详解】解：x+2y=6，∴2y=6-x，∴y=(6-x)/2，故答案为：(6-x)/2．',
  code='D39-FIX-MISMATCH', detail='rid731722 题型二第10题(填空); 解析尾部混入题型三横幅+解方程例题题干; 解析版p25读图双佐证; 答案2误标→(6-x)/2; 剥离p25_1占位图与尾部混入模块'),
}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'qtype',q['qtype'],'护栏',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'images:',repr(q['images']))
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39b_{ts}'); os.makedirs(bk,exist_ok=True)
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
