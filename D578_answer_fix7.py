# -*- coding: utf-8 -*-
"""D578 第七批：17 条正本解析版【答案】明文确认。dry-run, --apply 落盘。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX=[
 (1838170,'D','正本期中卷02第2题【答案】D: 498200000000=4.982×10¹¹, answer原B错挂'),
 (1839739,'B','正本湘教期末卷第3题【答案】B: 1650万=1.65×10⁷, answer原A错挂'),
 (1849696,'A','正本代数式综合测试: 同类项 n+2=3→n=1,2m-1=3→m=2=选项A, 解析明文故选A, answer原D错挂'),
 (1861651,'A','正本概率分层练习: 必然事件 A 三角形外角和360°, answer原B错挂'),
 (1862341,'C','正本北师大期末卷02第3题【答案】C: 1300000=1.3×10⁶, answer原A错挂'),
 (1952448,'D','正本图形与坐标提升卷: AB∥x轴 a+1=2→a=1=选项D, 解析明文故选D, answer原C错挂'),
 (1957891,'D','正本四边形专项变式14-1【答案】D: 正八边形配正四边形, answer原C错挂'),
 (2192379,'C','正本反比例专题05第36题【答案】C: 矩形面积|ab|=6, answer原A错挂'),
 (2192387,'D','正本反比例专题05第54题【答案】D: -2<x<0或x>3, answer原A错挂'),
 (2192888,'B','正本反比例专题01: k-6=(-1)(-2)=2>0 一、三象限=选项B, answer原C错挂'),
 (2205432,'A','正本分式专项解析版【答案】A: x=4-m>0且排除增根m=3, answer原C错挂'),
 (2211350,'D','正本数据收集测试: 丙户籍网随机最具代表性=选项D, 解析明文故选D, answer原A错挂'),
 (2227076,'B','正本沪科期中卷第5题【答案】B: 能推出a>b共2个, answer原A错挂'),
 (2258911,'B','正本科学计数法分层: 83730000000=8.373×10¹⁰=选项B, answer原A错挂'),
 (2259128,'C','正本函数图象分层: 二四象限角平分线 m=2→P(3,-3)=选项C, 解析明文故选C, answer原A错挂'),
 (2259134,'B','正本函数图象分层第3题【答案】B: B(2,8)或(2,-2), answer原A错挂'),
 (2259491,'C','正本有理数乘除分层: 乘积为0 a=0或b=0=选项C, 解析明文故选C, answer原A错挂'),
]
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows={}
for q,new,note in FIX:
    r=con.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone(); rows[q]=r
    print(f'#{q} rid={r["resource_id"]} answer {r["answer"]} -> {new}')
con.close()
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd578_answer_fix7_{ts}'); os.makedirs(bk,exist_ok=True)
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
