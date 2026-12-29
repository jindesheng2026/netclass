# -*- coding: utf-8 -*-
"""D548 清理 analysis 内全库不存在的悬空 IMG 死链文本。dry-run 默认, --apply 落盘。
只动 analysis 文本; stem/options/images/answer 不变; 全库 media 索引确认文件不存在。"""
import os,sys,sqlite3,re,json,datetime,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
MEDIA=os.path.join(ROOT,'data','media')
idx=collections.defaultdict(list)
for rid in os.listdir(MEDIA):
    d=os.path.join(MEDIA,rid)
    if not os.path.isdir(d): continue
    for fn in os.listdir(d): idx[fn].append(rid)

def strip_dead(ana,imgs):
    dead=[]
    for fn in re.findall(r'【IMG:([^】]+)】',ana or ''):
        if fn not in imgs and fn not in idx: dead.append(fn)
    if not dead: return ana,[]
    for fn in dead:
        ana=ana.replace(f'【IMG:{fn}】','')
    # 去掉清理后孤立换行/多余空白
    ana=re.sub(r'\n\s*\n+','\n',ana).strip()
    return ana,dead

con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
g=set(x[0] for x in con.execute('SELECT qid FROM golden_truth'))
an=set(x[0] for x in con.execute('SELECT question_id FROM answers'))
mb=set(x[0] for x in con.execute('SELECT qid FROM manual_block'))
plan=[]; hit=0; total_dead=0
for r in con.execute("SELECT * FROM questions WHERE pickable=1"):
    qid=r['id']
    if qid in g or qid in an or qid in mb or qid in EX: continue
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    new_ana,dead=strip_dead(r['analysis'] or '',imgs)
    if dead:
        hit+=1; total_dead+=len(dead)
        plan.append((r,new_ana,dead))
print('命中题:',hit,' 死链引用:',total_dead)
for r,new,dead in plan[:8]:
    print('='*50,f"#{r['id']} rid{r['resource_id']} dead={dead}")
    print('  OLD:',repr((r['analysis'] or '')[-70:])); print('  NEW:',repr(new[-70:]))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd548_dead_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
rids=set()
for r,new,dead in plan:
    qid=r['id']; rid=r['resource_id']; rids.add(rid)
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D548-DEAD',r['qtype'],r['has_answer'],r['stem'],r['options'],r['answer'],r['analysis'],r['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D548-DEAD','FIX',f'清除analysis内全库不存在的悬空IMG死链{len(dead)}处: {";".join(dead[:3])}','d548',ts))
    w.execute('UPDATE questions SET analysis=? WHERE id=?',(new,qid))
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('完成 清理%d题 死链%d 备份%s 基线后 %s'%(len(plan),total_dead,bk,after)); w.close()
