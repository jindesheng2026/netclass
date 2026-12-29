# -*- coding: utf-8 -*-
"""D39 错挂回填第九批: 1946993 花店应用题。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
qid=1946993
FIX=dict(answer='B', images='[]', set_has=1,
 ana='【分析】本题考查二元一次方程组的应用，设一束康乃馨成本为 x 元，一束百合花成本为 y 元，根据"按康乃馨和百合花各 5 束搭配需成本 80 元，按 3 束康乃馨和 4 束百合花搭配需成本 58 元"列出方程组即可求解，读懂题意列出方程或函数解析式是解题的关键．\n【详解】解：设一束康乃馨成本为 x 元，一束百合花成本为 y 元，由题意可得：{5x+5y=80, 3x+4y=58}，解得：{x=6, y=10}，答：一束康乃馨成本为 6 元，一束百合花成本为 10 元．故选：B．',
 code='D39-FIX-MISMATCH', detail='rid737671 5.3二元一次方程组应用 第3题; 解析整段错挂新定义综合题; 解析版p17读图双佐证; 答案空→B(康乃馨6元百合10元); 剥离p53两张错位坐标几何图(E/G/H/F阴影面积),本题纯文字,images清空; 回填方程组应用题解析')

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
guard=(g+a+m>0) or qid in EX
print('护栏',g,a,m,'OLD ans',repr(q['answer']),'images',q['images'])
if guard: sys.exit('护栏跳过')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm9_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,q['resource_id'],FIX['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
  (qid,q['resource_id'],FIX['code'],'FIX',FIX['detail'],'d39',ts))
w.execute('UPDATE questions SET answer=?,analysis=?,images=?,has_answer=? WHERE id=?',(FIX['answer'],FIX['ana'],FIX['images'],FIX['set_has'],qid))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(q['resource_id'],q['resource_id'],q['resource_id']))
w.commit(); w.close(); print('已落盘',qid,'备份',bk)
