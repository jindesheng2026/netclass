# -*- coding: utf-8 -*-
"""D548 答案/解析截图错挂选项尾: 剔 options 尾 IMG 引用, 剥离冗余解析答案图。dry-run 默认。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
# qid: (保留images, 剔options尾IMG)
FIX={
 2185186:dict(keep=['p734506_p36_3.png'],
   detail='rid734506 菱形动点选择题; 选项D尾部错挂【答案】C+解析整段截图p36_1/p37_1; analysis已有文字版; 剔选项尾IMG, 仅留题干双图p36_3'),
 1916510:dict(keep=[],
   detail='rid736284 一元二次方程a/b/c选择题; 选项D尾部错挂【答案】D截图p1_1; p2_1为解析整段图, analysis已有文字版; 剔选项尾IMG, images清空'),
}
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
plan=[]
for qid,fx in FIX.items():
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: print(qid,'不在库'); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    opts=json.loads(q['options'] or '[]')
    new_opts=[]
    for o in opts:
        o2=re.sub(r'【IMG:[^】]+】','',o).strip()
        new_opts.append(o2)
    new_opts_json=json.dumps(new_opts,ensure_ascii=False)
    new_images=json.dumps(fx['keep'],ensure_ascii=False)
    print('='*60,'#%d rid%s 护栏g/a/m=%d/%d/%d'%(qid,q['resource_id'],g,a,m),'跳过' if guard else '可修')
    print(' OLD opts:',q['options']); print(' NEW opts:',new_opts_json)
    print(' OLD img:',q['images']); print(' NEW img:',new_images)
    if not guard: plan.append((q,fx,new_opts_json,new_images))
con.close()
if not APPLY: print('\n[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd548_optimg_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx,opts_json,img_json in plan:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D548-OPTIMG',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D548-OPTIMG','FIX',fx['detail'],'d548',ts))
    w.execute('UPDATE questions SET options=?,images=? WHERE id=?',(opts_json,img_json,qid))
    print('已落盘',qid)
for rid in {q['resource_id'] for q,_,_,_ in plan}:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit(); w.close(); print('备份',bk)
