# -*- coding: utf-8 -*-
"""D578 第六批：E盘docx解析版明文确认。dry-run, --apply 落盘。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX=[
    (1734334,'B','正本幂的运算题型解析版明文“故选:B”: (π−√3)⁰=1正确, answer原C错挂'),
    (2188857,'C','正本求值专题解析版明文“故选:C”: a²+b²+ab=8,(a²-b²)²=45=选项C, answer原D错挂'),
]
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows={}
for q,new,note in FIX:
    r=con.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone(); rows[q]=r
    print(f'#{q} rid={r["resource_id"]} answer {r["answer"]} -> {new}')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd578_answer_fix6_{ts}'); os.makedirs(bk,exist_ok=True)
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
