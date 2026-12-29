# -*- coding: utf-8 -*-
"""D39c 全库精扫残留第二批: 20 条回源对齐修复。
FIX 字段: answer/ana/set_has/images(None=不动,'[]'=清空)/options(None=不动,json=替换)/qtype(可选)
"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

ANA_G2_1857022=('【分析】根据不等式的定义进行判断即可，本题考查不等式的识别，熟练掌握其定义是解题的关键．\n'
 '【详解】解：① x-1≥1 是不等式；② x+2 是代数式，不是不等式；③ -2<0 是不等式；④ x-y=0 是等式，不是不等式；⑤ x+2y≤0 是不等式；则不等式有①③⑤，共 3 个，故选：B．')
ANA_G2_1879457=('【分析】根据一元一次不等式组的定义判断即可．\n'
 '【详解】解：① {x>-2, x<3} 是一元一次不等式组；② {x>0, x+2>4} 是一元一次不等式组；③ {x+1>0, y-4<0} 含有两个未知数，不是一元一次不等式组；④ {x+3>0, x<-7} 是一元一次不等式组；⑤ {x²+2>4, x³+2>4} 未知数次数不是 1，不是一元一次不等式组；其中是一元一次不等式组的有 3 个，故选：B．')
ANA_G2_1881139=('【分析】本题考查不等式的识别，一般地，用不等号表示不相等关系的式子叫做不等式，主要依据不等式的定义来判断．\n'
 '【详解】解：① x+y=1 是等式；② x-y 是多项式；③ x+2y 是多项式；④ x²-y≥1 是不等式；⑤ x<0 是不等式；其中不等式有④⑤，共 2 个，故选：A．')
ANA_G2_1881144=('【分析】根据一元一次不等式组的定义，根据共含有一个未知数、未知数的次数是 1 来判断．\n'
 '【详解】解：① {x>-2, x<3} 是一元一次不等式组；② {x>0, x+2>4} 是一元一次不等式组；③ {x+1>0, y-4<0} 含有两个未知数，不是一元一次不等式组；④ {x+3>0, x<-7} 是一元一次不等式组；⑤ {x²+1>x, x³+2>4} 未知数次数不是 1，不是一元一次不等式组；其中是一元一次不等式组的有 3 个，故选：B．')
ANA_G2_1881899=('【分析】由不等号（>，<，≥，≤，≠）连接的式子叫不等式，本题考查不等式的定义，熟练掌握其定义是解题的关键．\n'
 '【详解】解：不等式有：① -3<0；② a+b>0；④ x≠5；⑤ x+2≤y+3；③ x=2 是等式，不是不等式；∴共有 4 个，故选：C．')
ANA_G2_1956964=('【分析】此题考查了一元一次不等式组的辨别能力，根据一元一次不等式组的定义判断即可．\n'
 '【详解】解：∵③中含有 x、y 两个未知数，⑤中未知项的次数不仅是 1，∴不等式组③、⑤不是一元一次不等式组；而①、②、④都符合一元一次不等式组的概念，它们都是一元一次不等式组，故选：B．')
ANA_G3_1947038=('【分析】本题考查了二元一次方程的定义，解题的关键是掌握只含有两个未知数，并且未知数的最高次数是 1 的整式方程叫做二元一次方程，根据概念逐个判断即可得答案．\n'
 '【详解】解：2x-3y=5 是二元一次方程；3x-y+2z=0 含有三个未知数，不是二元一次方程；2x+4y 是代数式，不是方程；5x-y>0 是不等式，不是方程；故为二元一次方程的有 1 个，故选：A．')
ANA_G4_1947007=('【分析】本题考查的是二元一次方程组的应用，根据题意可得 8+x+6=6+7+2，8+x+6=5+y+x，再进一步求解即可．\n'
 '【详解】解：由题意可得：8+x+6=6+7+2，8+x+6=5+y+x，解得：x=1，y=9．故答案为：1，9．')
ANA_G5_2090702=('【分析】本题考查了三角形的定义，掌握"在同一平面内，由三条线段首尾顺次连接形成的封闭图形叫做三角形"是解题关键．\n'
 '【详解】解：由三角形的定义可知，只有 C 选项的图形是三角形，故选：C．')
ANA_G6_2127105=('【分析】此题主要考查等式的性质，解题的关键是熟知移项的特点．根据等式的基本性质：等式两边同时加上或减去同一个数或同一个整式，等式两边仍相等；等式两边同时乘以或除以一个不为 0 的数，等式两边仍相等，作相应变形进而判断．\n'
 '【详解】解：A、根据等式的性质 1，等式 x-1=3 两边都加 1，可得 x=4，原变形正确，故此选项不符合题意；B、根据等式的性质 1，等式 -x-1=x 两边都加上 2x，可得 x-1=3x，原变形错误，故此选项符合题意；C、等式 x-3=y-3 两边都加上 3，得 x=y，再减去 y，可得 x-y=0，原变形正确，故此选项不符合题意；D、等式 3x+4=2x 两边都减去 4，得 3x=2x-4，再减去 2x，可得 3x-2x=-4，原变形正确，故此选项不符合题意；故选：B．')
ANA_G7_2135522=('【分析】如果每 5 名同学打一个篮球，有些同学就会没有球打，就有 5x<50；如果每 6 名同学打一个篮球，其中有一个篮球打的人数就会不足 6 人，就有 6x>50>6(x-1) 即可．\n'
 '【详解】解：设篮球数为 x，根据题意可得：{5x<50，6x>50，6(x-1)<50}．')
ANA_W1_1916202=('【分析】本题考查了位似图形的定义，对应边互相平行（或共线）且每对对应顶点所在的直线都经过同一点的两个相似多边形叫做位似图形，根据位似图形的定义判断即可．\n'
 '【详解】解：A、不属于位似图形，故本选项不符合题意；B、属于位似图形，故本选项符合题意；C、不属于位似图形，故本选项不符合题意；D、不属于位似图形，故本选项不符合题意；故选：B．')
ANA_W2_2129415=('【分析】本题考查了因式分解的应用，熟练掌握因式分解的方法是解题的关键，先因式分解，然后将式子的值代入进行计算即可求解．\n'
 '【详解】解：原式=2(2m-n)³-5n(n-2m)²=2(2m-n)³-5n(2m-n)²=(2m-n)²[2(2m-n)-5n]=(2m-n)²(4m-7n)；当 2m-n=3，4m-7n=1 时，原式=3²×1=9．')

FIX={
 1482665:dict(answer='D', images='[]', set_has=1, ana='', code='D39-FIX-MISMATCH',
   detail='rid1403 第7题(统计集中趋势选择); 解析错挂坐标几何面积题, 错位坐标图p1403_p2_2剥离; 答案册仅给答案D无详解, 机器不补写解析, 清空错挂解析; 答案D保留'),
 1482719:dict(answer='D', images='[]', set_has=1, ana='', code='D39-FIX-MISMATCH',
   detail='rid1448 同题多卷(统计集中趋势选择); 解析错挂坐标几何题, 错位坐标图剥离; 答案册无详解, 清空错挂解析; 答案D保留'),
 1482741:dict(answer='D', images='[]', set_has=1, ana='', code='D39-FIX-MISMATCH',
   detail='rid1467 同题多卷(统计集中趋势选择); 解析错挂坐标几何题, 错位坐标图剥离; 答案册无详解, 清空错挂解析; 答案D保留'),
 1483000:dict(answer='D', images='[]', set_has=1, ana='', code='D39-FIX-MISMATCH',
   detail='rid1640 同题多卷(统计集中趋势选择); 解析错挂坐标几何题, 错位坐标图剥离; 答案册无详解, 清空错挂解析; 答案D保留'),
 1857022:dict(answer='B', images=None, set_has=1, ana=ANA_G2_1857022, code='D39-FIX-MISMATCH',
   detail='rid732020 题型一不等式定义判断选择; 答案/解析错挂羽毛球购买方案方程组应用; 解析版p14读图双佐证; 答案羽毛球串→B(①③⑤,3个); 回填不等式定义判断解析'),
 1879457:dict(answer='B', images=None, set_has=1, ana=ANA_G2_1879457, code='D39-FIX-MISMATCH',
   detail='rid732902 一元一次不等式组个数选择; 答案/解析错挂头盔批发方程组应用; 解析版p15读图双佐证; 答案头盔串→B(①②④,3个); 回填不等式组定义判断解析'),
 1881139:dict(answer='A', images=None, set_has=1, ana=ANA_G2_1881139, code='D39-FIX-MISMATCH',
   detail='rid732974 不等式定义判断选择; 解析错挂方程组应用; 解析版p12读图双佐证; 答案C误标→A(④⑤,2个); 回填不等式定义判断解析'),
 1881144:dict(answer='B', images=None, set_has=1, ana=ANA_G2_1881144, code='D39-FIX-MISMATCH',
   detail='rid732974 一元一次不等式组个数选择; 答案/解析错挂A/B模型价格方程组应用; 解析版p19读图双佐证; 答案模型串→B(①②④,3个); 回填不等式组定义判断解析'),
 1881899:dict(answer='C', images=None, set_has=1, ana=ANA_G2_1881899, code='D39-FIX-MISMATCH',
   detail='rid733079 不等式个数选择; 解析错挂方程组应用; 解析版p11读图双佐证; 答案C正确(①②④⑤,4个)保留; 回填不等式定义判断解析'),
 1956964:dict(answer='B', images=None, set_has=1, ana=ANA_G2_1956964, code='D39-FIX-MISMATCH',
   detail='rid738056 一元一次不等式组个数选择; 解析错挂不等式组定义判断他题; 解析版p9读图双佐证; 答案B正确(①②④,3个)保留; 回填不等式组定义判断解析'),
 1947038:dict(answer='A', images=None, set_has=1, ana=ANA_G3_1947038, code='D39-FIX-MISMATCH',
   detail='rid737680 二元一次方程个数选择; 答案空, 解析错挂方程组解求●; 解析版p9读图双佐证; 补答案A(仅2x-3y=5,1个); 回填二元一次方程定义判断解析'),
 1947007:dict(answer='1，9', images=None, set_has=1, ana=ANA_G4_1947007, code='D39-FIX-MISMATCH',
   detail='rid737671 幻方填数填空; 答案/解析错挂捐赠油锯灭火器方程组; 解析版p25读图双佐证; 答案油锯串→x=1,y=9; 回填幻方方程组解析'),
 2090702:dict(answer='C', images=None, set_has=1, qtype='choice', ana=ANA_G5_2090702, code='D39-FIX-MISMATCH',
   detail='rid732377 三角形图形选择; 答案/解析错挂三角形中线面积方程组; 解析版p12读图双佐证; 答案方程组串→C; qtype fill→choice; 回填三角形定义判断解析'),
 2127105:dict(answer='B', images=None, set_has=1, ana=ANA_G6_2127105, code='D39-FIX-MISMATCH',
   detail='rid739555 等式变形错误选择; 解析错挂客轮流水行船+工人生产方程组; 解析版p24读图双佐证; 答案D误标→B; 回填等式性质移项辨析解析'),
 2135522:dict(answer='{5x<50，6x>50，6(x-1)<50}', images=None, set_has=1, ana=ANA_G7_2135522, code='D39-FIX-MISMATCH',
   detail='rid741182 篮球分组列不等式组解答题; 答案B误标, 解析错挂不等式组定义判断选择; 解析版p40-p41读图双佐证; 答案B→不等式组; 回填由实际问题抽象不等式组解析'),
 2148023:dict(answer='(1)3；(2)x=2；(3)x=3，y=4', images=None, set_has=1, ana='', code='D39-FIX-MISMATCH',
   detail='rid743329 新运算a⊗b=2a+b三问; 答案/解析错挂A/B商品标价打折方程组(21题); 解析版p18读图双佐证; 答案购物串→(1)3;(2)x=2;(3)x=3,y=4; 源卷仅给答案无详解, 机器不补写解析, 清空错挂解析; 题干符号拍平属D10另立'),
 2148040:dict(answer='(1)3；(2)x=2；(3)x=3，y=4', images=None, set_has=1, ana='', code='D39-FIX-MISMATCH',
   detail='rid743330 同题多卷(新运算a⊗b=2a+b三问); 答案/解析错挂购物打折方程组; 解析版p18读图双佐证; 答案购物串→(1)3;(2)x=2;(3)x=3,y=4; 源卷无详解, 清空错挂解析'),
 1916202:dict(answer='B', images=None, set_has=1, qtype='choice', ana=ANA_W1_1916202, code='D39-FIX-MISMATCH',
   detail='rid736172 位似图形判断选择; 答案A误标, 解析错挂位似中心+直线AA′解析式他题; 解析版p9读图双佐证; 答案A→B; qtype fill→choice; 回填位似图形定义判断解析'),
 2129415:dict(answer='(2m-n)²(4m-7n)，9', images=None, set_has=1, qtype='fill', options='[]', ana=ANA_W2_2129415, code='D39-FIX-MISMATCH',
   detail='rid739808 因式分解求值填空; 答案C误标, 选项整段错挂"判断是否是因式分解"选择题A-D, 解析错挂该选择题逐项判断; 解析版p15读图双佐证; 答案C→分解结果+值9; qtype choice→fill, 剥离错挂选项; 回填因式分解求值解析; 题干尾部目录横幅残留属D7另立'),
 2124430:dict(answer='(2m-n)²(4m-7n)，9', images=None, set_has=1, qtype='fill', options='[]', ana=ANA_W2_2129415, code='D39-FIX-MISMATCH',
   detail='rid739369 同题多卷(因式分解求值填空); 答案C误标, 选项整段错挂判断选择题A-D, 解析错挂该选择题; 解析版p14读图双佐证; 答案C→分解结果+值9; qtype choice→fill, 剥离错挂选项; 回填因式分解求值解析; 题干尾部目录横幅残留属D7另立'),
}

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print('缺失',qid); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'qtype',q['qtype'],'护栏',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'qtype:',q['qtype'],'->',fx.get('qtype',q['qtype']))
    print('OLD opt:',(q['options'] or '')[:60])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39c_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d39',ts))
    sets=['answer=?','analysis=?','has_answer=?']
    args=[fx['answer'],fx['ana'],fx['set_has']]
    if fx['images'] is not None:
        sets.append('images=?'); args.append(fx['images'])
    if fx.get('qtype'):
        sets.append('qtype=?'); args.append(fx['qtype'])
    if fx.get('options') is not None:
        sets.append('options=?'); args.append(fx['options'])
    args.append(qid)
    w.execute(f"UPDATE questions SET {','.join(sets)} WHERE id=?",args)
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
