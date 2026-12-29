# -*- coding: utf-8 -*-
"""D39 错挂解析回填修复第二批。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 1961193:dict(
  answer='C', images='[]', set_has=1,
  ana='【分析】本题主要考查了平移的定义，平移是物体沿直线移动且方向不变的运动．\n【详解】解：∵A 钟摆运动是旋转，B 汽车雨刷运动是旋转，D 车轮转动是旋转，均不是平移；C 传送带上行李箱运动是沿直线移动且方向不变，∴是平移．故选：C．',
  code='D39-FIX-MISMATCH', detail='rid738306 3.1图形平移 题型一第1题; 解析整段错挂; 解析版p18读图双佐证选项一致; 答案空→C; 剥离p64三张错位坐标系几何图(images清空); 回填平移定义解析'),
 1946858:dict(
  answer='A', images='[]', set_has=1,
  ana='【分析】需根据定义逐一分析选项，即可解答．\n【详解】A、2x-y-z=0，含有三个未知数 x、y、z，且每个未知数的次数都是 1，是整式方程，符合三元一次方程的定义，故符合题意；B、xyz=1，项 xyz 的次数为 1+1+1=3，是三元三次方程，不符合"一次"的要求，故不符合题意；C、y+3z=7，只含有两个未知数 y、z，是二元一次方程，不符合"三元"的要求，故不符合题意；D、xy+xz=2，未知数的项 xy、xz 的次数为 1+1=2，是三元二次方程，不符合"一次"的要求，故不符合题意．故选：A．\n【点睛】本题考查了三元一次方程的定义，熟练掌握三元一次方程需同时满足三个未知数、未知数的项次数为 1、整式方程是解题的关键．',
  code='D39-FIX-MISMATCH', detail='rid737673 5.5三元一次方程组 题型一第1题; 解析整段错挂; 解析版p6读图双佐证; 答案A正确不动; 回填三元一次方程定义解析'),
 1881683:dict(
  answer='B', images=None, set_has=1,
  ana='【知识点】判断是否是二元一次方程组\n【分析】本题考查了二元一次方程组的定义，牢记"①方程组中的两个方程都是整式方程；②方程组中共含有两个未知数；③每个方程都是一次方程"是解题的关键．利用二元一次方程组的定义，逐一分析各方程组，即可得出结论．\n【详解】解：①{5x=y, x+y=4}，符合二元一次方程组的定义；②{5x-6y=5, 2x-7=8}，符合二元一次方程组的定义；③{3x+y=51, z-6=41}，含有三个未知数；④{x=4, y=-3}，符合二元一次方程组的定义；⑤{xy=6, y-x=2}，方程组中的第一个方程中含未知数的项的次数是二次．所以是二元一次方程组的有 3 个．故选：B．',
  code='D39-FIX-MISMATCH', detail='rid733078 第十章二元一次方程组 题型一第3题; 解析整段错挂; 解析版p12读图双佐证; 答案库内C误标→B(3个); 回填二元一次方程组定义解析; 题干方程组原式图保留'),
 1879452:dict(
  answer='C', images='[]', set_has=1,
  ana='【知识点】不等式的定义\n【分析】由不等号(>，<，≥，≤，≠)连接的式子叫不等式．本题考查了不等式的定义，熟练掌握不等式的定义是解题的关键．\n【详解】解：不等式有：①-3<0；②a+b>0；④x≠5；⑤x+2≤y+3；∴共有 4 个．故选：C．',
  code='D39-FIX-MISMATCH', detail='rid732902 第七章一元一次不等式 巩固训练第1题; 解析整段错挂; 解析版p10读图双佐证; 答案C正确不动; 回填不等式定义解析'),
 1914481:dict(
  answer='D', images='[]', set_has=1,
  ana='【分析】本题考查的知识点是二次函数的图象与性质，二次函数与一元二次方程的关系，解题关键是熟练掌握二次函数与一元二次方程的关系．根据二次函数的图象与性质，二次函数与一元二次方程的关系即可找到说法正确的选项．\n【详解】解：∵抛物线 y=-x²+2 中 x² 的系数<0，∴抛物线开口向下，A 选项说法错误；抛物线 y=-x²+2 的顶点坐标为(0,2)，∴B 选项说法错误；∵抛物线开口向下，∴在对称轴的右侧，y 随 x 的增大而减小，C 选项说法错误；∵一元二次方程 -x²+2=0 中 0-4×(-1)×2=8>0，∴该方程有两个不等实数根，即抛物线 y=-x²+2 与 x 轴有两个交点，D 选项说法正确．故选：D．',
  code='D39-FIX-MISMATCH', detail='rid736100 21.2.1二次函数图象性质 题型02第4题; 解析整段错挂; 解析版p12读图双佐证; 答案D正确不动; 回填抛物线性质解析'),
}

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print(qid,'不在库'); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'护栏 g/a/m=',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),' NEW ans:',repr(fx['answer']),' images:',repr(q['images'])[:60])
    print('NEW ana:',repr(fx['ana'])[:120])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39mm2_{ts}'); os.makedirs(bk,exist_ok=True)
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
