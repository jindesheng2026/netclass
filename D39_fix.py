# -*- coding: utf-8 -*-
"""D39 定点回源修复:
2258472 rid731664: 题干 3−1/3x=4 塌陷回补; 解析剥离错挂他题(方程的解检验)段, 按解析版还原本题解析。
1850154 rid731678: 题干/解析绝对值竖线 |a|=2,|b|=7 丢失, 按解析版还原(四组 |a+b|)。
答案均已核对正确, 不动。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

STEM_472='利用等式性质补全下列解方程过程：3 − 1/3 x = 4'
ANA_472=('【分析】利用等式性质 1 和等式性质 2 判断即可。\n'
 '【解答】根据等式性质 1，两边同时减 3，可得 3 − 1/3 x − 3 = 4 − 3，于是 −1/3 x = 1。'
 '根据等式性质 2，两边同时乘以 −3，可得 x = −3。\n'
 '【点评】此题考查了解一元一次方程及等式的性质，熟练掌握等式的性质是解本题的关键。')

STEM_154='若 |a|=2，|b|=7，求 a+b 的绝对值．'
ANA_154=('【分析】本题考查了绝对值和有理数的加减运算．先根据绝对值的意义求出 a、b 的值，再分情况计算即可．\n'
 '【详解】解：∵|a|=2，|b|=7，\n'
 '∴a=±2，b=±7，\n'
 '当 a=2，b=7 时，|a+b|=9，\n'
 '当 a=2，b=−7 时，|a+b|=5，\n'
 '当 a=−2，b=7 时，|a+b|=5，\n'
 '当 a=−2，b=−7 时，|a+b|=9；\n'
 '综上所述，a+b 的绝对值为 5 或 9．')

FIX={
 2258472:dict(stem=STEM_472,ana=ANA_472,code='D39-FIX-STEM',
   detail='题干 3−1/3x=4 塌陷回补(PDF学生版+解析版双佐证); 解析剥离错挂他题(方程的解检验)段, 按解析版还原本题分析/解答/点评; 答案核对正确不动'),
 1850154:dict(stem=STEM_154,ana=ANA_154,code='D39-FIX-ABS',
   detail='题干/解析绝对值竖线 |a|=2,|b|=7 丢失, 按解析版还原(四组 |a+b|=9/5); 答案 5或9 核对正确不动'),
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
    print('OLD ana:',repr(q['analysis'])[:400])
    print('NEW ana:',repr(fx['ana'])[:400])
    print('answer(不动):',repr(q['answer']))
    if not guard: rows.append((q,fx))
con.close()

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39fix_{ts}'); os.makedirs(bk,exist_ok=True)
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
