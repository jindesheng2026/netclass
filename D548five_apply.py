# -*- coding: utf-8 -*-
"""D548 5条错挂回源对齐: FIX 回填/归位, DEL 不可重建出池。dry-run 默认, --apply 落盘。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

# 2283832 虾池 FIX
A832_ans='养殖过程海水渗漏，导致地下淡水咸化，附近表土盐碱化，影响农作物和地表植物的生长，影响当地居民的生活．废水造成附近海域污染、海水富营养化．'
A832_ana=('【分析】对当地环境的不利影响主要从材料中“废水多经地表流入海洋．引水、蓄水、排水过程都有渗漏”可能带来的问题进行分析．\n'
 '【解答】解：此题关键是对“引水、蓄水、排水过程都有渗漏”的理解和分析，高位虾池养殖过程中，导致大量海水渗漏，进而导致地下水变咸，附近土壤盐碱化，从而影响农作物和植被的生长，废水多经地表流入海洋，造成附近海域污染，海水出现富营养化现象．')

# 2283848 古村落: 源卷答案/解答断尾悬尾, 不回填残片; 摘错挂, 留分析提示, 缺答案留池
A848_ans=''
A848_ana='【分析】村民生活在村中对促进当地旅游业健康发展的作用可从居民生活习惯，居民留在村落中的作用等几方面思考．'

# 2281671 感应开关 FIX(解析/点睛归位, 答案为接线图)
A671_ana=('只有夜间且有人摸门把手时，锁孔旁的LED灯才亮，否则LED灯不亮，说明感应开关S1、光敏开关S2不能独立工作、即为串联，共同控制LED灯，据此进行解答。由题意可知，感应开关S1、光敏开关S2串联共同控制LED灯，如下图所示：\n'
 '【点睛】本题考查了串并联电路的设计，根据题意得出两开关的连接方式是关键。')

FIX={
 2283832:dict(rid=745777, ans=A832_ans, ana=A832_ana,
   img='["p745777_011.png"]', cut='\n【考点】', has=1,
   detail='rid745777 2016新课标I地理选修6虾池; 答案/解析错挂勘察加半岛三问; 回源docx段327-330双佐证; 回填虾池不利影响答案与解析; 剥离stem尾部考点/专题/分析段; 题干虾池剖面图011保留'),
 2283848:dict(rid=745778, ans=A848_ans, ana=A848_ana,
   img='["p745778_011.png"]', cut='\n【考点】', has=0,
   detail='rid745778 2017新课标I地理选修3古村落; 答案/解析错挂苔原带植物多样性四问; 回源docx段281-283; 源卷解答/答案断尾悬尾, 不回填残片不补写; 摘除错挂ANA/ANS, 留分析提示, 题干与古村落实拍图011保留, 缺答案留池'),
 2281671:dict(rid=745407, ans='', ana=A671_ana,
   img='["p745407_116.png","p745407_117.png","p745407_118.png"]', cut='\n【答案】', has=0,
   detail='rid745407 2018深圳物理感应开关电路连接; 解析错挂浮力称重圆柱体实验; 回源docx段511-514; 题干内嵌解析段/点睛归位analysis; 答案为串联接线图117/118, 文本无答案值; 题干实物图116+答案图117/118保留'),
}
DEL={
 2268311:dict(rid=744507, detail='rid744507 2023陕西压轴几何最值(两问); 题干已知条件字母/数值与答案段全塌陷(OMML公式对象文本层不可提取), 回源教师版docx段229-263文本层同样塌陷; ANA错挂对称点矩形段; 多步推导与图对应边界机器不可判, 不可重建, 出池'),
 2273017:dict(rid=744965, detail='rid744965 同上重复副本; 题干/答案塌陷, 回源docx文本层塌陷, ANA错挂; 不可重建, 出池'),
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
    idx=stem.find(fx['cut'])
    stem_new=stem[:idx].rstrip() if idx>=0 else stem
    print('='*60); print('FIX',qid,'rid',q['resource_id'])
    print(' stem旧尾:',repr(stem[-50:])); print(' stem新尾:',repr(stem_new[-50:]))
    print(' NEW ans:',repr(fx['ans'][:60]))
    planF.append((q,fx,stem_new))
for qid,dx in DEL.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print(qid,'MISSING'); continue
    if qid in guard: continue
    print('DEL',qid,'rid',q['resource_id'],'题长',len(q['stem'] or ''))
    planD.append((q,dx))
before={'total':con.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
        'pool':con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('基线',before); con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd548_five_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
rids=set()
for q,fx,stem_new in planF:
    qid=q['id']; rid=q['resource_id']; rids.add(rid)
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D548-FIX',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D548-FIX','FIX',fx['detail'],'d548',ts))
    w.execute('UPDATE questions SET stem=?,answer=?,analysis=?,images=?,has_answer=? WHERE id=?',
        (stem_new,fx['ans'],fx['ana'],fx['img'],fx['has'],qid))
    print('已回填',qid)
for q,dx in planD:
    qid=q['id']; rid=q['resource_id']; rids.add(rid)
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D548-DEL',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D548-DEL','DELETE',dx['detail'],'d548',ts))
    w.execute('DELETE FROM questions WHERE id=?',(qid,))
    print('已出池',qid)
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('完成 回填%d 出池%d 备份%s'%(len(planF),len(planD),bk),'基线后',after); w.close()
