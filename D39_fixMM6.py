# -*- coding: utf-8 -*-
"""D39 错挂回填第六批。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
FIX={
 1952840:dict(answer='A', images=None, set_has=1,
  ana='【分析】本题考查了平移与轴对称的性质，根据点的平移得 B 的坐标(1,2)，根据轴对称的性质得出 C 的坐标是(1,-2)，即可求解．\n【详解】解：点 A(-1,2) 向右平移 2 个单位长度得到的 B 的坐标为(-1+2,2)，即(1,2)，则点 B 关于 x 轴的对称点 C 的坐标是(1,-2)，故选：A．',
  code='D39-FIX-MISMATCH', detail='rid737919 4.3.2坐标平面内图形平移 题型三第4题; 解析整段错挂; 解析版p27读图双佐证; 答案库内C误标→A(1,-2); 保留A(-1,2)网格图; 回填平移+轴对称解析'),
 1964791:dict(answer='C', images=None, set_has=1,
  ana='【分析】先由点 A 的平移得到平移方式，再根据平移方式得到答案即可．\n【详解】∵△ABC 的顶点 A 坐标是(1,-2)，经平移后，得到其对应点 A₁(-1,3)，∴平移方式为向左平移 2 个单位，向上平移 5 个单位，∴△ABC 的内部任意一点 D 坐标是(x,y)，则其对应点 D₁ 坐标一定是(x-2,y+5)．故选：C．\n【点睛】此题考查了坐标系中的平移，找到平移方式是解题的关键．',
  code='D39-FIX-MISMATCH', detail='rid738455 18.4图形的运动与坐标 题型二第4题; 解析整段错挂; 解析版p8读图双佐证; 答案C正确不动; 回填图形平移坐标解析'),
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
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm6_{ts}'); os.makedirs(bk,exist_ok=True)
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
