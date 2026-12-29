# -*- coding: utf-8 -*-
"""D39 绝对值竖线丢失族 - 回源修复第二批。
仅放已回源 PDF 渲染双佐证的题。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 1850049:dict(
  stem='如果 |x| = 7，则 x =______．',
  ana='本题考查了绝对值的意义，根据绝对值的定义直接进行求解即可．\n解：∵ |x| = 7，\n∴x = ±7，\n故答案为：±7．',
  code='D39-FIX-ABS',
  detail='绝对值竖线 |x|=7 丢失(题干/解析), 按解析版page10题型五24题渲染还原; 答案 ±7 核对正确不动'),
 1842914:dict(
  stem='已知a,b互为相反数，|c|=5，求a+b+c 的值',
  ana='本题主要考查了相反数，绝对值的性质，求代数式的值．根据相反数的性质和绝对值的性质，可得 a+b=0，c=±5，再代入，即可求解．\n解：∵a,b互为相反数，\n∴a+b=0，\n∵|c|=5，\n∴c=±5，\n当c=5时，a+b+c=(a+b)+c=0+5=5，\n当c=-5时，a+b+c=(a+b)+c=0+(-5)=-5．',
  code='D39-FIX-ABS',
  detail='绝对值竖线 |c|=5 丢失(题干/解析), 按冀教3.4解析版p22渲染还原; 答案 ±5 核对正确不动'),
 1842915:dict(
  stem='若有理数 x、y 满足 |x|=5，|y|=2，且 |x+y|=x+y，求 x-y 的值．',
  ana='本题考查了绝对值以及有理数的加减法．根据 |x|=5，|y|=2，求出 x=±5，y=±2，然后根据|x+y|=x+y，可得 x+y≥0，然后分情况求出 x-y 的值．\n解：∵|x|=5，\n∴x=±5，\n又|y|=2，\n∴y=±2，\n又∵|x+y|=x+y，\n∴x+y≥0，\n∴x=5，y=±2，\n当 x=5，y=2时，x-y=5-2=3，\n当 x=5，y=-2时，x-y=5-(-2)=7．',
  code='D39-FIX-ABS',
  detail='绝对值竖线 |x|=5,|y|=2,|x+y|=x+y 丢失(题干/解析), 按冀教3.4解析版p22第12题渲染还原; 答案 3或7 核对正确不动'),
 1899190:dict(
  stem='若有理数 x，y 满足 |x|=7，|y|=4，且 |x+y|=x+y，则 x-y=．',
  ana='解：∵|x|=7，|y|=4，\n∴x=±7，y=±4，\n∵|x+y|=x+y，\n∴x+y≥0，\n∴x=7，y=4 或 x=7，y=-4，\n∴x-y=7-4=3 或 x-y=7-(-4)=7+4=11，故答案为：3 或 11．',
  code='D39-FIX-ABS',
  detail='绝对值竖线 |x|=7,|y|=4,|x+y|=x+y 丢失; 剥离解析尾部错挂的"易错陷阱六科学记数法"他题段; 按易错点01解析版p13变式5-3还原; 答案 3或11 核对正确不动'),
 2186054:dict(
  stem='若有理数 x，y 满足 |x|=7，|y|=4，且 |x+y|=x+y，则 x-y=．',
  ana='解：∵|x|=7，|y|=4，\n∴x=±7，y=±4，\n∵|x+y|=x+y，\n∴x+y≥0，\n∴x=7，y=4 或 x=7，y=-4，\n∴x-y=7-4=3 或 x-y=7-(-4)=7+4=11，故答案为：3 或 11．',
  code='D39-FIX-ABS',
  detail='绝对值竖线 |x|=7,|y|=4,|x+y|=x+y 丢失; 剥离解析尾部错挂的"易错陷阱六科学记数法"他题段; 同卷副本seq34; 答案 3或11 核对正确不动'),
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
    print('OLD ana:',repr(q['analysis'])[:300])
    print('NEW ana:',repr(fx['ana'])[:300])
    print('answer(不动):',repr(q['answer']))
    if not guard: rows.append((q,fx))
con.close()

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39abs_{ts}'); os.makedirs(bk,exist_ok=True)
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
