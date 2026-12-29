# -*- coding: utf-8 -*-
"""D545 补丁: 带空格页码/学科网公司名/公众号广告行补删。幂等, dry-run, --apply。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
def cls(s):
    s=s.strip()
    if not s: return None
    if re.match(r'^\d{1,2}\s*/\s*\d{1,3}$',s): return 'page'
    if re.search(r'(有限公司|股份有限公司|教育科技)',s) and not re.search(r'[，。；：？！、]',s) and len(s)<30: return 'comp'
    if re.search(r'关注公众号|公众号【|获取更多.{0,8}资料|获取更多中考备考|初中同步资料|更多深圳中考升学',s) and len(s)<50: return 'contact'
    return None
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
cand=[]; guard=[]
for r in rows:
    stem=r['stem'] or ''; lines=stem.split('\n'); kept=[]; dropped=[]
    for ln in lines:
        c=cls(ln)
        if c: dropped.append((c,ln.strip())); continue
        kept.append(ln)
    if not dropped: continue
    new=re.sub(r'\n{3,}','\n\n','\n'.join(kept)).strip()
    if len(new)<6 or len(re.findall(r'[一-龥]',new))<4: continue
    if new==stem: continue
    if r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX: guard.append(r['id']); continue
    cand.append((r,new,dropped))
print('候选',len(cand),'护栏',len(guard))
for r,new,d in cand[:6]: print('='*50,f"#{r['id']}",d,'NEW:',repr(new[:70]))
db.close()
if not APPLY:
    print('\n[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd545_patch_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row; w.execute('PRAGMA busy_timeout=900000')
n=0
for r,new,d in cand:
    qid=r['id']
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=? WHERE id=?",(new,qid))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,r['resource_id'],'D545-PATCH','FIX','带空格页码/学科网公司名/公众号广告页眉行补删','d545',ts))
    n+=1
w.commit()
print('已补删',n,'备份',bk,{'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]})
w.close()
