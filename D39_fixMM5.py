# -*- coding: utf-8 -*-
"""D39 错挂回填第五批。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1951844:dict(answer='A', images=None, set_has=1,
  ana='【分析】此题考查了数对表示位置的方法：第一个数字表示列，第二个数字表示行．聪聪坐在第3列第2行，明明坐在聪聪正后方的第一个位置上，则说明明明与聪聪在同一列，明明是在第 2+1=3 行，由此利用数对表示位置的方法即可解答．\n【详解】解：根据题干分析可得：明明与聪聪在同一列，即第3列，明明是在第 2+1=3 行，由此利用数对表示为：(3,3)，故选：A．',
  code='D39-FIX-MISMATCH', detail='rid737901 4.1平面直角坐标系 第5题; 解析整段错挂; 解析版p17读图双佐证; 答案库内D误标→A(3,3); 回填数对位置解析'),
 1950379:dict(answer='B', images=None, set_has=1,
  ana='【分析】本题考查根据图像法解一元一次方程．根据题意利用图像即可得到本题答案．\n【详解】解：∵直线 y=-1/5 x+b 经过点 A(-2,3)，∴关于 x 的方程 -1/5 x+b=3 的解为 x=-2，故选：B．',
  code='D39-FIX-MISMATCH', detail='rid737860 12.3.2一次函数与一元一次方程 题型一第3题; 解析整段错挂; 解析版p17题干/p18解析读图双佐证; 答案B正确不动; 保留A(-2,3)坐标系图; 回填图像法解方程解析'),
 1946895:dict(answer='D', images=None, set_has=1,
  ana='【分析】本题考查了一次函数的图像和交点问题，属于简单题，熟悉一次函数图像交点的含义是解题的关键．根据一次函数图像的交点即为方程的解，即可解答．\n【详解】解：∵直线 y=mx+n 与 y=px+q 相交于点 A(-4,2)，∴关于 x 的方程 mx+n=px+q 的解是 x=-4．故选：D．',
  code='D39-FIX-MISMATCH', detail='rid737672 5.4二元一次方程组与一次函数 题型二第4题; 解析整段错挂; 解析版p10题干/p11解析读图双佐证; 答案D正确不动; 保留A(-4,2)两直线交点图; 回填交点即方程解解析'),
 1950388:dict(answer='B', images='[]', set_has=1,
  ana='【分析】直线 y=mx+n 与 x 轴的交点的横坐标就是函数值为 0 时的方程的解，根据题意得到一次函数 y=mx+n 的图象与 x 轴的交点为(2,0)，进而得到一次函数 y=-mx-n 的图象与 x 轴的交点为(2,0)，由于一次函数 y=-mx-n 的图象向右平移一个单位得到 y=-m(x-1)-n，即可求得一次函数 y=-m(x-1)-n 的图象与 x 轴的交点坐标．\n【详解】解：∵方程的解为 x=2，∴当 x=2 时 mx+n=0；∴一次函数 y=mx+n 的图象与 x 轴的交点为(2,0)，∴一次函数 y=-mx-n 的图象与 x 轴的交点为(2,0)，∵一次函数 y=-mx-n 的图象向右平移一个单位得到 y=-m(x-1)-n，∴一次函数 y=-m(x-1)-n 的图象与 x 轴的交点坐标是(3,0)，故选：B．',
  code='D39-FIX-MISMATCH', detail='rid737860 12.3.2 题型三第12题; 解析整段错挂; 解析版p22/p23读图双佐证; 答案B正确不动; 剥离p52错位综合几何图(l1/l2/A/P/Q),本题纯文字,images清空; 回填方程解判断交点解析'),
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
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'images:',repr(q['images'])[:50])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm5_{ts}'); os.makedirs(bk,exist_ok=True)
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
