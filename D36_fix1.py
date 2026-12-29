# -*- coding: utf-8 -*-
"""D36 C档第一批: 答案字段点拨/考点串入, 答案值从stem详解尾段/读图确证后回填。
存疑8条(学生版/原卷版/不可读.doc/循环小数图)留档待回源, 本轮不落盘。
"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 153051:dict(answer='60', code='D36-FIX-ANSWER',
   detail='rid44688 fill 正方体框架铁丝; answer错装"易错提示"点拨段; stem名师详解尾5×12=60回填; 点拨段剥离; stem详解段剥离属D539另族'),
 153193:dict(answer='1', code='D36-FIX-ANSWER',
   detail='rid44665 fill 两数和2积图求差; answer错装易错提示; stem详解尾"两数差是1"回填; 点拨剥离'),
 153200:dict(answer='36', code='D36-FIX-ANSWER',
   detail='rid44665 fill 第10个正方形直角三角形个数; answer错装易错提示; stem详解尾(10-1)×4=36回填; 点拨剥离'),
 153597:dict(answer='10', code='D36-FIX-ANSWER',
   detail='rid44672 fill 圆柱高; answer错装易错提示; stem详解尾188.4÷18.84=10回填; 点拨剥离'),
 1571924:dict(answer='27', code='D36-FIX-ANSWER',
   detail='rid51714 fill 大圆面积; answer错装易错提示; stem详解尾小圆24÷8=3,大圆3×9=27回填; 点拨剥离'),
 1571509:dict(answer='5/6，4/9', code='D36-FIX-ANSWER',
   detail='rid51710 fill 比例两空; answer错装易错提示; 详解尾图040=5/6、044=4/9读图双佐证(题干035=2/5,036=5/6,037=3/4,038=2/5验算一致); 点拨剥离'),
 1571549:dict(answer='5/6，4/9', code='D36-FIX-ANSWER',
   detail='rid52095 同题多卷(比例两空); 答案图与rid51710一致(040=5/6,044=4/9); 点拨剥离'),
 1571615:dict(answer='5/6，4/9', code='D36-FIX-ANSWER',
   detail='rid52094 同题多卷(比例两空); 答案图长一致(040=5/6,044=4/9); 点拨剥离'),
 77009:dict(answer='最大 4/3，最小 6/7', code='D36-FIX-ANSWER',
   detail='rid40920 教师版 fill 三数比大小; answer错装"我的好方法"点拨; 题图003=4/3,004=5/4,005=6/7读图,最大4/3最小6/7; 点拨剥离'),
 174575:dict(answer='＞，＞，＞', code='D36-FIX-ANSWER',
   detail='rid36350 solve 小数大小比较; answer尾部"我的好方法"点拨串入, 本体答案＞，＞，＞保留; 剥尾部点拨段'),
}

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print('缺失',qid); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'qtype',q['qtype'],'护栏',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']))
    print('OLD ana:',repr((q['analysis'] or '')[:40]))
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd36_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d36',ts))
    w.execute("UPDATE questions SET answer=?,has_answer=1 WHERE id=?",(fx['answer'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
