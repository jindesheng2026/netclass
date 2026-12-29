# -*- coding: utf-8 -*-
"""D578 第二批答案字母错挂修正。dry-run 默认, --apply 落盘。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX=[
    (447270,'B','正本龙华高一上期末物理第5题解答段明文“故选:B”; v=6t a=6, B(100km/h<5s)正确, answer原A错挂'),
    (1176954,'B','正本27校联考答案表选择题第6题=B; 频率0.33对应剪刀1/3, answer原C错挂'),
    (1173351,'C','原卷版题干选项映射一致; ①②③正确④错误共3个=选项C; 库内解析结论C, answer原B错挂'),
    (1191122,'D','原卷版题干选项映射一致; x>y时不成立的是D(-3x+6<-3y+6); 库内解析判D, answer原B错挂'),
]
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows={}
for q,new,note in FIX:
    r=con.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone(); rows[q]=r
    print(f'#{q} rid={r["resource_id"]} answer {r["answer"]} -> {new} | {note[:40]}')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd578_answer_fix2_{ts}'); os.makedirs(bk,exist_ok=True)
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
