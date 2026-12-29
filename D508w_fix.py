# -*- coding: utf-8 -*-
"""D508W 曹老师数学页眉广告族: 摘横幅/二维码/水印残图 + 回填塌陷答案(PDF回源双佐证)。"""
import os,sys,sqlite3,re,json,datetime,gc
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

# qid: 摘图(IMG文件名), 保留images, answer, analysis(None=不动), stem_extra
JOBS={
 1291575:{
   'drop':['p27548_p3_7.png'],
   'keep_img':[],
   'answer':'（1）xz（x+2y）²；（2）3（x+y）（x﹣y）．',
   'analysis':None,
 },
 1291572:{
   'drop':['p27548_p3_6.png'],
   'keep_img':['p27548_p2_4.png'],
   'answer':'3√3/4',
   'analysis':
     '【分析】作 AM⊥BC 于 M，∠ABC＝60°，AB＝2，得 BM＝1，AM＝√3，S▱ABCD＝BC·AM＝3√3；AD∥BC，BO＝DO，△BOE≌△DOF，阴影面积为▱面积的 1/4。\n'
     '【解答】解：作 AM⊥BC 于 M，∠AMB＝90°，∠BAM＝30°，BM＝1，AM＝√(2²﹣1²)＝√3，S▱ABCD＝3√3；又 AD∥BC，OB＝OD，∠OBE＝∠ODF，△BOE≌△DOF（ASA），S△BOE＝S△DOF，故阴影面积＝3√3/4。\n'
     '【点评】本题考查了平行四边形的性质、三角形与四边形的面积关系，全等三角形的判定和性质，熟练掌握平行四边形的性质是解决问题的关键．',
 },
 1291578:{
   'drop':['p27548_p4_4.png','p27548_p18_5.png','p27548_p18_4.png','p27548_p18_6.png'],
   'keep_img':['p27548_p18_1.png','p27548_p18_2.png','p27548_p18_3.png'],
   'answer':'（1）5 元/千克；（2）4320 元',
   'analysis':None,
 },
}

def strip_imgs(text,drop):
    if not text: return text
    for d in drop:
        text=re.sub(r'【IMG:'+re.escape(d)+r'】','',text)
    text=re.sub(r'[ \t]*\n[ \t]*','\n',text).strip()
    return text

con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
plan=[]
for qid,job in JOBS.items():
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    g=con.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(qid,)).fetchone()[0]
    a=con.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    m=con.execute('SELECT count(*) FROM manual_block WHERE qid=?',(qid,)).fetchone()[0]
    if g+a+m>0 or qid in EX: print('护栏跳过',qid); continue
    new_stem=strip_imgs(q['stem'],job['drop'])
    new_ana=q['analysis'] if job['analysis'] is None else job['analysis']
    if job['analysis'] is None:
        new_ana=strip_imgs(q['analysis'],job['drop'])
    plan.append((q,new_stem,new_ana,job['answer'],json.dumps(job['keep_img'],ensure_ascii=False),job['drop']))
con.close(); gc.collect()

for q,ns,na,ans,imgj,drop in plan:
    print('='*70)
    print(q['id'],'摘图',drop)
    print('  NEW STEM:',ns)
    print('  NEW IMG :',imgj)
    print('  NEW ANA :',(na or '')[:90])
    print('  NEW ANS :',repr(ans))

if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd508w_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,ns,na,ans,imgj,drop in plan:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D508W-AD',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D508W-AD','FIX','摘页眉广告横幅/人像二维码/水印残图; PDF回源回填塌陷答案','d36',ts))
    w.execute('UPDATE questions SET stem=?,analysis=?,answer=?,images=? WHERE id=?',(ns,na,ans,imgj,qid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
