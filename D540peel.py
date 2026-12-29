# -*- coding: utf-8 -*-
"""D540 详解段混入题干剥离：单题+ANS一致+ana空, 尾部解析段挪 analysis。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
LEAD=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】','【考点】','【点评】','【名师点睛】']
ANS_TAG=r'【答案】'
OTHER=r'【(?:分析|详解|思路点拨|思路分析|名师详解|解题过程|解答|解析|考点|点评|名师点睛)】'
TAGMAP={'【分析】':'分析：','【详解】':'详解：','【思路点拨】':'思路点拨：','【思路分析】':'思路分析：',
 '【名师详解】':'名师详解：','【解题过程】':'解题过程：','【解答】':'解答：','【解析】':'解析：','【考点】':'考点：','【点评】':'点评：','【名师点睛】':'名师点睛：'}
def clean_tail(tail):
    # 剔除【答案】段(值已在 answer 字段)
    m=re.search(r'【答案】.*?(?='+OTHER+r'|$)',tail,re.S)
    ana=tail
    if m: ana=ana[:m.start()]+ana[m.end():]
    for k,v in TAGMAP.items(): ana=ana.replace(k,v)
    return ana.strip()

db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
cand=[]
for r in rows:
    stem=r['stem'] or ''
    if not any(t in stem for t in LEAD): continue
    ans=(r['answer'] or '').strip(); ana=(r['analysis'] or '').strip()
    if ana: continue
    if stem.count('【答案】')!=1: continue
    pos=[(stem.find(t),t) for t in LEAD if stem.find(t)>=0]; pos.sort(); i,tag=pos[0]
    pre=stem[:i].strip()
    if len(pre)<6: continue
    seg=stem.split('【答案】',1)[1]
    seg=re.split(OTHER,seg)[0]
    ac=re.sub(r'[．。\s；;，,、]','',ans); sc=re.sub(r'[．。\s；;，,、]','',seg)
    if not (ac and ac in sc): continue
    if r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX: continue
    tail=stem[i:]
    cand.append((r,pre,clean_tail(tail)))
print('候选',len(cand))
empty_ana=[c[0]['id'] for c in cand if not c[2]]
short_stem=[c[0]['id'] for c in cand if len(c[1])<10]
print('剥后ANA空',len(empty_ana),empty_ana[:10])
print('剥后STEM<10字',len(short_stem),short_stem[:10])
for c in cand[:5]:
    r,pre,ana=c
    print('='*60); print(f"#{r['id']} rid{r['resource_id']}")
    print('STEM_NEW:',repr(pre[:100]))
    print('ANA_NEW :',repr(ana[:140]))
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 备份归档后剥离落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd540_peel_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
n=0
for r,pre,ana in cand:
    qid=r['id']
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=?, analysis=? WHERE id=?",(pre,ana,qid))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,r['resource_id'],'D540-PEEL','FIX','尾部【答案】/分析/详解段剥离挪analysis,stem留题面','d540',ts))
    n+=1
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已剥离',n,'备份',bk,'基线',after); w.close()
