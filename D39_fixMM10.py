# -*- coding: utf-8 -*-
"""D39 错挂回填第十批: 1901125 / 1901128 抛物线结论判断。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1901125:dict(answer='C', images=None, set_has=1,
  ana='【分析】本题考查了二次函数的图象及性质、二次函数与一元二次方程、二次函数的对称性，掌握二次函数的图象及性质，利用数形结合思想解决问题是解题的关键．根据二次函数的对称性可判断①，根据该抛物线与 x 轴的另一个交点在(-2,0)和(-1,0)，并结合图像可知，当 x=-1 时，y>0，可判断②，根据抛物线的顶点坐标为(1,n)，可得抛物线 y=ax²+bx+c 与直线 y=n 有唯一一个交点，进而可得方程有两个相等的实数根，由 Δ=0 可判断③，由抛物线顶点坐标得到 y最大值=n，即可得到直线 y=n+1 与抛物线没交点，即一元二次方程 ax²+bx+c=n+1 没实数根，进而可判断④．\n【详解】解：∵抛物线的顶点坐标为(1,n)，∴抛物线的对称轴为直线 x=1，∵抛物线与 x 轴的一个交点在点(3,0)和(4,0)之间，∴该抛物线与 x 轴的另一个交点在点(-2,0)和(-1,0)，故①不符合题意；∵该抛物线与 x 轴的另一个交点在点(-2,0)和(-1,0)，∴当 x=-1 时，y=a-b+c>0，故②符合题意；∵抛物线的顶点坐标为(1,n)，∴抛物线 y=ax²+bx+c 与直线 y=n 有唯一一个交点，∴方程 ax²+bx+c=n 有两个相等的实数根，∵Δ=b²-4a(c-n)=0，∴b²=4a(c-n)，故③符合题意；∵抛物线 y=ax²+bx+c 的开口向下，顶点坐标为(1,n)，∴y最大值=n，∴直线 y=n+1 与抛物线没有交点，即一元二次方程 ax²+bx+c=n+1 没实数根，故④不符合题意．故选：C．',
  code='D39-FIX-MISMATCH', detail='rid734800 难点新考法06 第4题(2024广东模拟); 解析整段错挂和谐点综合题; 解析版p4题干/p45解析读图双佐证; 答案空→C(②③); 保留(1,n)坐标系图; 回填抛物线系数结论判断解析'),
 1901128:dict(answer='C', images='["p734800_p5_2.png"]', set_has=1,
  ana='【分析】本题考查的是二次函数的图象与性质，熟练的利用数形结合的方法解题是关键；由当 x=-1 时，y=a-b+c>0，可判断①，由函数的最小值 y<-2，可判断②，由抛物线的对称轴为直线 x=-b/2a，且 1/2<-b/2a<3/2，可判断③，由 x=1 时 y=a-b+c>0，当 x=3 时 y=9a+3b+c>0，可判断④，由根与系数的关系可判断⑤．\n【详解】解：①∵抛物线开口向上，-1<x₁<0，2<x₂<3，∴当 x=-1 时，y=a-b+c>0，故①不符合题意；②∵抛物线 y=ax²+bx+c 过点 C(0,-2)，∴函数的最小值 y<-2，∴ax²+bx+c=-2 有两个不相等的实数根，∴方程 ax²+bx+c+2=0 有两个不相等的实数根，故②符合题意；③∵-1<x₁<0，2<x₂<3，∴抛物线的对称轴为直线 x=-b/2a，且 1/2<-b/2a<3/2，∴1<-b/a<3，而 a>0，∴-3a<b<-a，∴a+b<0，故③不符合题意；④∵抛物线 y=ax²+bx+c 过点 C(0,-2)，∴c=-2，∵x=-1 时 y=a-b+c>0，即 3a-3b+3c>0，当 x=3 时 y=9a+3b+c>0，∴12a+4c>0，∴12a>8，∴a>2/3，故④符合题意；⑤∵-1<x₁<0，2<x₂<3，∴x₂-x₁>2，由根与系数的关系可得 x₁+x₂=-b/a，x₁x₂=c/a，∴(b²-4ac)/(4a²)=1/4[(x₁+x₂)²-4x₁x₂]=1/4(x₁-x₂)²>1/4×4=1，∴(b²-4ac)/(4a²)>1，∴b²-4ac>4a²，故⑤符合题意．故选：C．',
  code='D39-FIX-MISMATCH', detail='rid734800 第7题(2024四川广元中考); 解析整段错挂待定系数法综合题; 解析版p5题干/p49-p51解析读图双佐证; 答案空→C(3个:②④⑤); 保留C(0,-2)坐标系图; 剥离p96错位综合几何图(A/B/C/P/Q/H/D); 回填抛物线系数结论判断解析'),
}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'护栏',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'images:',repr(q['images'])[:60])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm10_{ts}'); os.makedirs(bk,exist_ok=True)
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
        w.execute('UPDATE questions SET answer=?,analysis=?,has_answer=? WHERE id=?',(fx['answer'],fx['ana'],fx['set_has'],qid))
    else:
        w.execute('UPDATE questions SET answer=?,analysis=?,images=?,has_answer=? WHERE id=?',(fx['answer'],fx['ana'],fx['images'],fx['set_has'],qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
