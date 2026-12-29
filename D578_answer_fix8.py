# -*- coding: utf-8 -*-
"""D578 第八批：multi 桶 9 条正本/验算佐证。dry-run, --apply 落盘。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX=[
 (447024,'B','正本深外高中园期中卷第7题: s1:s2=1:3,v1:v2=1:√2=选项B, 解析明文故选B, answer原A错挂'),
 (447036,'B','同 rid57183 重复题, 正本故选B, answer原A错挂'),
 (447083,'A','正本翠园中学期中卷第8题【故选:A】: 逆向匀加速 a=10,滑行45m=选项A, answer原B错挂'),
 (701316,'B','正本历史专题第17题解析: 社会制度不同=选项B, 故选B, answer原A错挂'),
 (1194207,'C','因式分解 (x+2)(x-3)=x²-x-6→a=-1,b=-6=选项C, 解析明文故选C, answer原B错挂'),
 (1862073,'B','正本轴对称分层卷: BF=2DE=10cm=选项B, 解析明文故选B, answer原A错挂'),
 (2126465,'D','正本有理数易错卷例2【答案】D: 任何有理数都可在数轴找到对应点, answer原C错挂'),
 (2188420,'B','正本垂线专题卷第9题【故选:B】: ∠GEB=20°=选项B, answer原D错挂'),
 (2189757,'B','同 rid735854 重复题, 正本故选B(20°), answer原D错挂'),
]
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows={}
for q,new,note in FIX:
    r=con.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone(); rows[q]=r
    print(f'#{q} rid={r["resource_id"]} answer {r["answer"]} -> {new}')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd578_answer_fix8_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,new,note in FIX:
    r=rows[q]
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{q}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(q,r['resource_id'],'D578-ANSFIX',r['qtype'],r['has_answer'],r['stem'],r['options'],r['answer'],r['analysis'],r['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (q,r['resource_id'],'D578-ANSFIX','FIX',note,'d578',ts))
    w.execute('UPDATE questions SET answer=? WHERE id=?',(new,q))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(r['resource_id'],r['resource_id'],r['resource_id']))
w.commit(); w.close()
v=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
tot=v.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
pool=v.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
for q,new,_ in FIX:
    a=v.execute('SELECT answer FROM questions WHERE id=?',(q,)).fetchone()
    print('verify',q,'answer=',a[0],'ok=',a[0]==new)
print('total',tot,'pool',pool)
v.close(); print('备份',bk)
