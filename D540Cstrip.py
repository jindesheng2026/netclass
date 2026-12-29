# -*- coding: utf-8 -*-
"""D540 C档截尾：ana已有、stem尾部冗余【答案】残片, 仅截stem, 不动 answer/analysis。dry-run 默认, --apply。"""
import os, sys, sqlite3, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
# 已判错挂/存疑, 不截尾, 另列错挂留档
EXCLUDE={2272022,2270192,2270292,2264725,2268841,2268616}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
cand=[]; guard=[]
for r in rows:
    stem=r['stem'] or ''; ana=(r['analysis'] or '').strip()
    if not ana: continue
    if '【答案】' not in stem: continue
    if r['id'] in EXCLUDE: continue
    if r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX: guard.append(r['id']); continue
    i=stem.find('【答案】'); after=stem[i+5:]
    if i/len(stem) < 0.75 or len(after)>40: continue
    if re.search(r'[（(]\s*[2-9]|[（(]1[）)]',after): continue
    if 'IMG' in after: continue  # 残片含答案图, 不截
    pre=stem[:i].rstrip().rstrip('\n').rstrip()
    if len(pre)<6: continue
    cand.append((r,pre))
print('截尾候选',len(cand),'护栏跳过',len(guard))
for r,pre in cand:
    print(f"#{r['id']} rid{r['resource_id']} ans={repr(r['answer'])}")
for r,pre in cand[:4]:
    print('='*55); print('STEM_NEW:',repr(pre[:120]))
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 备份归档后截尾落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd540_cstrip_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
n=0
for r,pre in cand:
    qid=r['id']
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=? WHERE id=?",(pre,qid))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,r['resource_id'],'D540-CSTRIP','FIX','ana已有,stem尾部冗余【答案】残片截尾,不动answer/analysis','d540',ts))
    n+=1
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已截尾',n,'备份',bk,'基线',after); w.close()
