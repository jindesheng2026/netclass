# -*- coding: utf-8 -*-
"""D578 第五批：739486 分式卷，正本解析版【答案】明文确认。dry-run, --apply 落盘。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX=[
    (2125895,'B','正本分式专项解析版第21题【答案】B: 最简公分母2(x+2)(x-1)(x+1), answer原D错挂'),
    (2205416,'C','正本解析版第8题【答案】C: 分式1/(x+5)无意义 x=-5, answer原D错挂'),
    (2205421,'C','正本解析版第14题【答案】C: x/(x-3)不正确项为C, answer原A错挂'),
    (2205434,'D','正本解析版第53题【答案】D: 增根 a=6, answer原A错挂'),
    (2205435,'A','正本解析版第54题【答案】A: 增根 m=-1, answer原D错挂'),
]
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows={}
for q,new,note in FIX:
    r=con.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone(); rows[q]=r
    print(f'#{q} rid={r["resource_id"]} answer {r["answer"]} -> {new}')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd578_answer_fix5_{ts}'); os.makedirs(bk,exist_ok=True)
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
