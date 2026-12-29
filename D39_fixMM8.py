# -*- coding: utf-8 -*-
"""D39 错挂回填第八批: 2228508 题型/答案/解析全错配, 回源对齐为 choice。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
qid=2228508
answer='C'; qtype='choice'; images='[]'; set_has=1
ana='【分析】本题考查了事件的分类与概率的意义，根据必然事件、不可能事件、随机事件的定义，结合概率的概念逐一判断选项即可．\n【详解】解：A、中奖率为 1/10 的奖券 10 张，仍有可能不中奖，"中奖"是随机事件，不是必然事件，故该选项不符合题意；B、200 件产品中只有 5 件次品，任意抽取 6 件，最多有 5 件次品，因此至少 1 件正品一定发生，是必然事件，不是不可能事件，故该选项不符合题意；C、汽车累计行驶 10000km，可能从未出现故障，也可能出现故障，该事件可能发生也可能不发生，属于随机事件，故该选项符合题意；D、明天降水概率为 80%，指明天降水的可能性为 80%，不是 80% 的时间下雨，故该选项不符合题意；故选：C．'
detail='rid743367 七下期中模拟卷 一选择题第1题; 题型/答案/解析四者全错配(库内solve挂方程组解); 回源解析版p8读图双佐证; qtype solve→choice; 答案错挂方程组解→C; 回填概率事件分类辨析解析'

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
guard=(g+a+m>0) or qid in EX
print('护栏',g,a,m,'OLD qtype',q['qtype'],'ans',repr(q['answer']),'images',q['images'])
if guard: sys.exit('护栏跳过')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm8_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,q['resource_id'],'D39-FIX-MISMATCH',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
  (qid,q['resource_id'],'D39-FIX-MISMATCH','FIX',detail,'d39',ts))
w.execute('UPDATE questions SET qtype=?,answer=?,analysis=?,images=?,has_answer=? WHERE id=?',(qtype,answer,ana,images,set_has,qid))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(q['resource_id'],q['resource_id'],q['resource_id']))
w.commit(); w.close(); print('已落盘',qid,'备份',bk)
