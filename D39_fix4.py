# -*- coding: utf-8 -*-
"""D39 竖线族第二批: 2258897(|m|=5,m²) / 1845174(|a|=3,|b|=4,a/b<0, 剥错位横幅图)。
dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 2258897:dict(
  stem='已知：a、b 互为倒数，c、d 互为相反数，|m|=5，n 是绝对值最小的数，求代数式 5ab-2023(c+d)+n+m² 的值．',
  ana='本题考查绝对值、相反数、倒数和有理数的混合运算，根据倒数、相反数和绝对值的意义得到，ab=1，c+d=0，m=±5，n=0，则m²=25，再代入5ab-2023(c+d)+n+m²计算即可得到答案．解题的关键是掌握求绝对值、相反数、倒数和有理数的混合运算．\n解：由题可得：ab=1，c+d=0，m=±5，n=0，\n∴m²=25，\n∴原式=5×1-2023×0+0+25，=30．',
  images=None,
  code='D39-FIX-ABS',
  detail='绝对值竖线 |m|=5 丢失(题干)已还原; 解析 m=±5 已正确; 顺带 m2→m² 下标还原; 按北京1.10解析版p11第3题渲染核对; 答案 30 不动'),
 1845174:dict(
  stem='若 |a|=3,|b|=4，且 a/b<0，则 a+b 的值是________．',
  ana='本题考查绝对值的定义及有理数的除法法则，根据绝对值的定义及有理数的除法法则确定a和b的值，从而计算其和．掌握相关法则正确判断a与b的符号是解题关键．\n\n解：∵|a|=3，|b|=4，\n∴a=±3，b=±4，\n又∵ a/b<0，\n∴a，b异号\n当a=3，b=-4时，a+b=-1\n当a=-3，b=4时，a+b=1\n故答案为：±1．',
  images='[]',
  code='D39-FIX-ABS',
  detail='绝对值竖线 |a|=3,|b|=4 与条件分数 a/b<0 拍平缺项已还原; 剥离题干/解析尾部错位的题型四黄底横幅图(p2_1/p12_1)并清空images; 按华师1.6.1解析版p11+学生版p2第18题渲染核对; 答案 ±1 不动'),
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
    print(qid,'rid',q['resource_id'],'护栏 g/a/m=',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD stem:',repr(q['stem']))
    print('NEW stem:',repr(fx['stem']))
    print('OLD ana:',repr(q['analysis'])[:280])
    print('NEW ana:',repr(fx['ana'])[:280])
    print('OLD images:',repr(q['images']),'NEW images:',fx['images'])
    print('answer(不动):',repr(q['answer']))
    if not guard: rows.append((q,fx))
con.close()

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39abs2_{ts}'); os.makedirs(bk,exist_ok=True)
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
        w.execute('UPDATE questions SET stem=?,analysis=? WHERE id=?',(fx['stem'],fx['ana'],qid))
    else:
        w.execute('UPDATE questions SET stem=?,analysis=?,images=? WHERE id=?',(fx['stem'],fx['ana'],fx['images'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close()
print('备份',bk)
