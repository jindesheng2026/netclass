# -*- coding: utf-8 -*-
"""D547 错挂回源处置: 4 条回填 FIX, 2 条不可重建出池 DEL。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

FIX={
 2268847:dict(),  # placeholder 防误删
 2268841:dict(
   rid=744557, answer='',
   ana='气温影响空气密度，气温高，空气密度小，则声速大，因而声速与气温有关，由此产生声音不一定由声源沿着直线传播的情况；晴天，地表迅速升温，地表附近的气温较上层的气温高，声音在地表附近的传播较上层快，于是在地面上的声源发出的声音向四周传播时是向上拐弯的，所以天气晴好，气温高会听不到汽笛声。阴雨天，天空中有云，能反射汽笛声，所以阴雨天能听到汽笛声。',
   images='[]', strip='【答案】见试题解答内容',
   detail='rid744557 声音特性卷 35题火车汽笛声; 解析错挂音叉波形作图题; 回源教师版段455双佐证; 回填气温/声速/声音拐弯解析; 剔除广告二维码大图022.jpg; 题干尾部答案残片剥离'),
 2270192:dict(
   rid=744616, answer='惯性；非平衡；沿a方向运动。',
   ana='（1）实心球被抛出后，由于惯性要保持原来的运动状态继续向前运动；\n（2）当实心球运动到最高点Q时，实心球受到的合力等于自身的重力，方向竖直向下，此时实心球所受的力不是平衡力，实心球处于非平衡状态；\n（3）当实心球运动到最高点Q时，在竖直方向速度是零，但由于惯性，在水平方向仍然运动，若此时所受的外力全部消失，据牛顿第一运动定律知，实心球将沿水平方向做匀速直线运动，即沿a方向运动。\n故答案为：惯性；非平衡；沿a方向运动。',
   images='["p744616_080.png"]', strip='【答案】惯性；非平衡；沿a方向运动。',
   detail='rid744616 八下物理易错精选 99题实心球惯性轨迹; 解析/答案错挂小车斜面阻力实验题; 回源解析版段1159-1162双佐证; 答案回填惯性/非平衡/沿a方向运动; 仅留题干轨迹图080, 剥离错挂小车实验图081-100'),
 2270292:dict(
   rid=744617, answer='惯性；非平衡；沿a方向运动。',
   ana='（1）实心球被抛出后，由于惯性要保持原来的运动状态继续向前运动；\n（2）当实心球运动到最高点Q时，实心球受到的合力等于自身的重力，方向竖直向下，此时实心球所受的力不是平衡力，实心球处于非平衡状态；\n（3）当实心球运动到最高点Q时，在竖直方向速度是零，但由于惯性，在水平方向仍然运动，若此时所受的外力全部消失，据牛顿第一运动定律知，实心球将沿水平方向做匀速直线运动，即沿a方向运动。\n故答案为：惯性；非平衡；沿a方向运动。',
   images='["p744617_080.png"]', strip='【答案】惯性；非平衡；沿a方向运动。',
   detail='rid744617 同上重复副本; 解析/答案错挂小车斜面阻力实验题; 回源解析版段1159-1162双佐证; 答案回填; 仅留080, 剥离错挂图081-100'),
 2268616:dict(
   rid=744549, answer='',
   ana='（1）丙车上的人则看到路边上的树木向西运动，说明丙车向东运动；\n（2）甲车上的人看到丙车相对于甲车向西运动，说明甲车也向东运动，并且甲车的速度比丙车大；\n（3）乙车上的人看到甲、丙两辆车都相对乙车向东运动，此时有三种可能：一是乙车向东运动，但比甲车和丙车的速度都小；二是静止；三是乙车向西运动。\n综上，甲车、丙车必定向东运动；乙车可能向东运动，但比甲、丙车要慢一些，可能静止，也可能向西运动。',
   images='[]', strip='【答案】见试题解答内容',
   detail='rid744549 运动描述卷 39题三车参照物; 解析错挂阳阳列车/小孩座位题; 回源教师版段407-410双佐证; 回填三车方向分析; 剔除广告二维码大图060.jpg; 题干尾部残片剥离'),
}
FIX.pop(2268847)

DEL={
 2264725:dict(rid=743593, detail='rid743593 有理数四则运算; 解析错挂数轴大小比较选择题; 回源解析版段405-413, 分式/指数为窄小图片公式对象, 文本层OMML分式=0, 图与步骤对应边界机器不可判, 解析不可重建, 出池'),
 2272022:dict(rid=744870, detail='rid744870 麦粒求和+树生长规律; 解析错挂邻补角补线题; 回源教师版段245-255, 结果分数与指数(5^2023/4、3^(n+1)/2)塌陷不可重建, 出池'),
}

con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
allq=list(FIX)+list(DEL)
ph=','.join('?'*len(allq))
g=set(x[0] for x in con.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",allq))
an=set(x[0] for x in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",allq))
mb=set(x[0] for x in con.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",allq))
guard=[q for q in allq if q in g or q in an or q in mb or q in EX]
print('护栏命中跳过:',guard)
planF=[]; planD=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print(qid,'MISSING'); continue
    if qid in guard: continue
    stem=q['stem'] or ''
    if fx['strip'] in stem:
        stem_new=re.sub(r'\n?'+re.escape(fx['strip'])+r'\s*$','',stem)
    else:
        stem_new=stem
    print('='*60); print('FIX',qid,'rid',q['resource_id'],'答长',len(q['answer'] or ''))
    print(' stem尾:',repr(stem[-40:])); print(' stem新尾:',repr(stem_new[-40:]))
    print(' OLD ana:',repr(q['analysis'])[:80])
    planF.append((q,fx,stem_new))
for qid,dx in DEL.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print(qid,'MISSING'); continue
    if qid in guard: continue
    print('DEL',qid,'rid',q['resource_id'],'题长',len(q['stem'] or ''),'答长',len(q['answer'] or ''))
    planD.append((q,dx))
before={'total':con.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
        'pool':con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('基线',before); con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd547_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
rids=set()
for q,fx,stem_new in planF:
    qid=q['id']; rid=q['resource_id']; rids.add(rid)
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D547-FIX',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D547-FIX','FIX',fx['detail'],'d547',ts))
    w.execute('UPDATE questions SET stem=?,answer=?,analysis=?,images=? WHERE id=?',(stem_new,fx['answer'],fx['ana'],fx['images'],qid))
    print('已回填',qid)
for q,dx in planD:
    qid=q['id']; rid=q['resource_id']; rids.add(rid)
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D547-DEL',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D547-DEL','DELETE',dx['detail'],'d547',ts))
    w.execute('DELETE FROM questions WHERE id=?',(qid,))
    print('已出池',qid)
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('完成 回填%d 出池%d 备份%s'%(len(planF),len(planD),bk),'基线后',after); w.close()
