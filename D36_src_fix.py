# -*- coding: utf-8 -*-
"""D36 遗留回源: 5 条 .doc 解析版经 LibreOffice 转 txt + 读图双佐证回填; 循环3条剥离详解段。"""
import os,sys,sqlite3,re,json,datetime,gc
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
SPLIT=re.compile(r'思路分析[:：]')

# 可修定稿
FIX={
 153600:{'answer':'3','analysis':
   '思路分析：本题主要考查了百分数的应用。出油率=油的重量÷大豆的重量×100％。\n'
   '名师详解：根据题意，因为出油率=油的重量÷大豆的重量×100％，要求需要大豆的重量，用油的重量除以出油率即可，即0.51÷17%＝3（吨）。',
   'stem':None},
 152938:{'answer':'1/3小时','analysis':
   '思路分析：求可以省多长时间，先根据小明从家骑车经过博物馆到游乐园的时间求出速度，再用路程÷速度求出从家骑车直接到游乐园的时间，最后求出省的时间。\n'
   '名师详解：【IMG:p43072_011.png】','stem':None},
}
# 循环小数三卷: 剥离详解段, 答案=循环小数(括号注明循环节)
CYC={
 1571168:{'rid':51843,'ans':'1.20030405（0030405上面加点）'},
 1571427:{'rid':51702,'ans':'1.20030405（0030405上面加点）'},
 1571468:{'rid':52087,'ans':'1.20030405（0030405上面加点）'},
}

con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row; con.execute('PRAGMA query_only=1')
plan=[]
for qid,fx in FIX.items():
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    g=con.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=con.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=con.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX: print('护栏跳过',qid); continue
    plan.append((q,fx['answer'],fx['analysis'],q['stem'],'FIX'))

for qid,cy in CYC.items():
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    g=con.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=con.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=con.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX: print('护栏跳过',qid); continue
    stem=q['stem']; mt=SPLIT.search(stem)
    if not mt: print(qid,'无详解段,跳过'); continue
    head=stem[:mt.start()].rstrip(' \n\r\t')
    tail=stem[mt.start():].strip()
    plan.append((q,cy['ans'],tail,head,'CYC-MOVE'))

con.close(); gc.collect()
for q,ans,ana,newstem,kind in plan:
    print('='*70)
    print(q['id'],kind,'rid',q['resource_id'])
    print('  NEW STEM:',newstem)
    print('  NEW ANA :',ana[:100])
    print('  NEW ANS :',repr(ans))

if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd36src_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,ans,ana,newstem,kind in plan:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D36-SRC-FIX',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D36-FIX-ANSWER','FIX','LibreOffice转txt+读图双佐证回填答案, 详解段挪analysis','d36',ts))
    w.execute('UPDATE questions SET answer=?,analysis=?,stem=? WHERE id=?',(ans,ana,newstem,qid))
    # 摘留档旗标(已回填闭环)
    w.execute("DELETE FROM quality_flags WHERE qid=? AND flag='issue_r02'",(qid,))
    w.execute("DELETE FROM q_issue_tags WHERE qid=? AND tag='answer_hold'",(qid,))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
