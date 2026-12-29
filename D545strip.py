# -*- coding: utf-8 -*-
"""D545 学而思/学科网等品牌刷屏行+网址/日期/页码/公司页眉页脚整行摘除。dry-run 默认, --apply。"""
import os, sys, sqlite3, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
BRAND_CH=set('学而思培优')
def is_brand(line):
    s=line.strip()
    if not s: return False
    rest=s.translate(str.maketrans('','','学而思培优　 '))
    return rest=='' and len(s)>=2 and any(c in s for c in '思培优')
def is_header(line):
    s=line.strip()
    if re.search(r'https?://|www\.',s): return True
    if re.match(r'^\d{4}/\d{1,2}/\d{1,2}\s+\d{1,2}:\d{2}',s): return True
    if re.match(r'^\d{1,2}/\d{1,2}$',s): return True
    if re.search(r'(有限公司|股份有限公司|教育科技|信息技术有限)',s):
        if re.search(r'[，。；：？！、（）]',s) or len(s)>30: return None
        return True
    return False
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
cand=[]; guard=[]
for r in rows:
    stem=r['stem'] or ''
    lines=stem.split('\n')
    kept=[]; dropped=0
    for ln in lines:
        if is_brand(ln) or is_header(ln): dropped+=1; continue
        kept.append(ln)
    if dropped==0: continue
    new=re.sub(r'\n{3,}','\n\n','\n'.join(kept)).strip()
    if len(new)<6: continue
    if r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX: guard.append(r['id']); continue
    cand.append((r,new,dropped))
print('候选',len(cand),'护栏跳过',len(guard))
for r,new,d in cand[:6]:
    print('='*55); print(f"#{r['id']} rid{r['resource_id']} 删{d}行")
    print('NEW:',repr(new[:120]))
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd545_brand_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
n=0
for r,new,d in cand:
    qid=r['id']
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=? WHERE id=?",(new,qid))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,r['resource_id'],'D545-BRAND','FIX','品牌刷屏行/网址/日期页码/公司页眉页脚整行摘除','d545',ts))
    n+=1
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已摘除',n,'备份',bk,'基线',after); w.close()
