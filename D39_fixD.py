# -*- coding: utf-8 -*-
"""D39 D盘竖线族回源修复(8题)。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 2257464:dict(
  stem='如果 |x| = 7，则 x =______．',
  ana='本题考查了绝对值的意义，根据绝对值的定义直接进行求解即可．\n解：∵ |x| = 7，\n∴x = ±7，\n故答案为：±7．',
  code='D39-FIX-ABS', detail='D盘 rid740915 人教1.2.4 |x|=7 竖线丢失(题干/解析); 解析版p11第3题渲染双佐证; 答案 ±7 核对正确不动'),
 2133536:dict(
  stem='已知a,b互为相反数，|c|=5，求a+b+c 的值',
  ana='本题主要考查了相反数，绝对值的性质，求代数式的值．根据相反数的性质和绝对值的性质，可得 a+b=0，c=±5，再代入，即可求解．\n解：∵a,b互为相反数，\n∴a+b=0，\n∵|c|=5，\n∴c=±5，\n当c=5时，a+b+c=(a+b)+c=0+5=5，\n当c=-5时，a+b+c=(a+b)+c=0+(-5)=-5．',
  code='D39-FIX-ABS', detail='D盘 rid740988 冀教3.4 |c|=5 竖线丢失; 解析版p23顶部渲染双佐证; 答案 ±5 核对正确不动'),
 2134354:dict(
  stem='若有理数 x、y 满足 |x|=3，|y|=2，且 xy>0，求 x-y 的值．',
  ana='本题考查了绝对值的性质，分类讨论思想，代数式的化简求值，首先依据绝对值的性质求得 x、y，然后结合条件 xy>0，分类讨论分析得出数值代入所求代数式即可，熟练掌握绝对值的性质及分类讨论思想是解题的关键．\n解：∵|x|=3，|y|=2，\n∴x=±3，y=±2，\n∵xy>0，\n∴ ① x=3，y=2，则 x-y=3-2=1；\n② x=-3，y=-2，则 x-y=-3-(-2)=-1；\n∴ x-y 的值为±1．',
  code='D39-FIX-ABS', detail='D盘 rid741051 北京版1.3 |x|=3,|y|=2,xy>0 竖线与乘积条件丢失; 学生版p4+解析版p21双佐证; 答案 ±1 核对正确不动'),
 2215969:dict(
  stem='若有理数 x、y 满足 |x|=3，|y|=2，且 xy>0，求 x-y 的值．',
  ana='本题考查了绝对值的性质，分类讨论思想，代数式的化简求值，首先依据绝对值的性质求得 x、y，然后结合条件 xy>0，分类讨论分析得出数值代入所求代数式即可，熟练掌握绝对值的性质及分类讨论思想是解题的关键．\n解：∵|x|=3，|y|=2，\n∴x=±3，y=±2，\n∵xy>0，\n∴ ① x=3，y=2，则 x-y=3-2=1；\n② x=-3，y=-2，则 x-y=-3-(-2)=-1；\n∴ x-y 的值为±1．',
  code='D39-FIX-ABS', detail='D盘 rid741051 同卷副本; |x|=3,|y|=2,xy>0; 学生版p4+解析版p21双佐证; 答案 ±1 核对正确不动'),
 2145835:dict(
  stem='已知 |m|=4，|n|=6，且 |m+n|=m+n，求 m-n 的值.',
  ana='由绝对值的性质可算出 m 和 n 的值，再由 |m+n|=m+n 可判断 m+n≥0，分情况讨论即可.\n解：∵|m|=4，|n|=6\n∴m=±4，n=±6\n又∵|m+n|=m+n\n∴m+n≥0\n当m=4 时，n=6，m-n=4-6=-2\n当m=-4时，n=6，m-n=-4-6=-10\n故答案为-2或-10.\n本题考查绝对值和有理数的减法，由 |m+n|=m+n 判断m+n≥0是解题的关键.',
  code='D39-FIX-ABS', detail='D盘 rid743247 |m|=4,|n|=6,|m+n|=m+n 竖线丢失; 解析版p28考点八第3题渲染双佐证; 剥离尾部混入的考点九四则混合运算他题段; 答案 -2或-10 核对正确不动'),
 2145884:dict(
  stem='已知 |m|=4，|n|=6，且 |m+n|=m+n，求 m-n 的值.',
  ana='由绝对值的性质可算出 m 和 n 的值，再由 |m+n|=m+n 可判断 m+n≥0，分情况讨论即可.\n解：∵|m|=4，|n|=6\n∴m=±4，n=±6\n又∵|m+n|=m+n\n∴m+n≥0\n当m=4 时，n=6，m-n=4-6=-2\n当m=-4时，n=6，m-n=-4-6=-10\n故答案为-2或-10.\n本题考查绝对值和有理数的减法，由 |m+n|=m+n 判断m+n≥0是解题的关键.',
  code='D39-FIX-ABS', detail='D盘 rid743248 副本; |m|=4,|n|=6,|m+n|=m+n; p28双佐证; 剥离考点九混入段; 答案 -2或-10 不动'),
 2149730:dict(
  stem='已知 |m|=4，|n|=6，且 |m+n|=m+n，求 m-n 的值.',
  ana='由绝对值的性质可算出 m 和 n 的值，再由 |m+n|=m+n 可判断 m+n≥0，分情况讨论即可.\n解：∵|m|=4，|n|=6\n∴m=±4，n=±6\n又∵|m+n|=m+n\n∴m+n≥0\n当m=4 时，n=6，m-n=4-6=-2\n当m=-4时，n=6，m-n=-4-6=-10\n故答案为-2或-10.\n本题考查绝对值和有理数的减法，由 |m+n|=m+n 判断m+n≥0是解题的关键.',
  code='D39-FIX-ABS', detail='D盘 rid743371 副本; |m|=4,|n|=6,|m+n|=m+n; p28双佐证; 剥离考点九混入段; 答案 -2或-10 不动'),
 2149779:dict(
  stem='已知 |m|=4，|n|=6，且 |m+n|=m+n，求 m-n 的值.',
  ana='由绝对值的性质可算出 m 和 n 的值，再由 |m+n|=m+n 可判断 m+n≥0，分情况讨论即可.\n解：∵|m|=4，|n|=6\n∴m=±4，n=±6\n又∵|m+n|=m+n\n∴m+n≥0\n当m=4 时，n=6，m-n=4-6=-2\n当m=-4时，n=6，m-n=-4-6=-10\n故答案为-2或-10.\n本题考查绝对值和有理数的减法，由 |m+n|=m+n 判断m+n≥0是解题的关键.',
  code='D39-FIX-ABS', detail='D盘 rid743372 副本; |m|=4,|n|=6,|m+n|=m+n; p28双佐证; 剥离考点九混入段; 答案 -2或-10 不动'),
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
    print('OLD stem:',repr(q['stem'])); print('NEW stem:',repr(fx['stem']))
    print('OLD ana:',repr(q['analysis'])[:200]); print('NEW ana:',repr(fx['ana'])[:200])
    print('answer(不动):',repr(q['answer']))
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39absD_{ts}'); os.makedirs(bk,exist_ok=True)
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
w.commit(); w.close(); print('备份',bk)
