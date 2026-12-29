# -*- coding: utf-8 -*-
"""D545 页眉页脚摘除: 页码/公司名/纯URL/日期页眉/独立联系方式广告行。品牌碎字混排与嵌正文URL留档。dry-run, --apply。"""
import os, sys, sqlite3, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
def classify(line):
    s=line.strip()
    if not s: return None
    if re.match(r'^\d{1,2}/\d{1,2}$',s): return 'page'
    if re.match(r'^第\s*\d+\s*页（共\s*\d+\s*页）$',s): return 'page'
    if re.match(r'^\d{4}/\d{1,2}/\d{1,2}(\s+\d{1,2}:\d{2})?(\s+\S.*)?$',s): return 'date'
    if re.fullmatch(r'https?://\S+',s) or re.fullmatch(r'www\.\S+',s): return 'url'
    if re.search(r'(有限公司|股份有限公司|教育科技|信息技术有限)',s):
        if re.search(r'[，。；：？！、（）]',s) or len(s)>30: return None
        return 'comp'
    if re.search(r'加.{0,6}微信|扫码|咨询电话|联系电话|报名热线|咨询热线|老师微信|微信二维码|公众号关注|电话报名|VX[:：]|vx[:：]',s) and len(s)<45 and not re.search(r'导语|填写|决赛|本文是|票价|本文介绍',s): return 'contact'
    return None
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
cand=[]; guard=[]
from collections import Counter
cc=Counter()
for r in rows:
    stem=r['stem'] or ''; lines=stem.split('\n'); kept=[]; dropped=[]
    for ln in lines:
        c=classify(ln)
        if c: dropped.append((c,ln.strip())); cc[c]+=1; continue
        kept.append(ln)
    if not dropped: continue
    new=re.sub(r'\n{3,}','\n\n','\n'.join(kept)).strip()
    if len(new)<6 or len(re.findall(r'[一-龥]',new))<4: continue
    if r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX: guard.append(r['id']); continue
    cand.append((r,new,dropped))
print('类别',dict(cc),'候选',len(cand),'护栏',len(guard))
for r,new,d in cand[:8]:
    print('='*55); print(f"#{r['id']} rid{r['resource_id']}",d)
    print('NEW:',repr(new[:100]))
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd545_head_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
n=0
for r,new,d in cand:
    qid=r['id']
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=? WHERE id=?",(new,qid))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,r['resource_id'],'D545-HEAD','FIX','页码/公司名/纯URL/日期页眉/联系方式广告行摘除','d545',ts))
    n+=1
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已摘除',n,'备份',bk,'基线',after); w.close()
