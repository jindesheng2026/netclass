# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, hashlib
from collections import defaultdict
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
rows=[]
with open(r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(r)
IMG_RE=__import__('re').compile(r'【IMG:([^】]+)】')
md5=defaultdict(lambda:{'n':0,'rids':set(),'dim':None,'size':None})
for r in rows:
    qid=int(r['qid']); rid=int(r['rid'])
    q=db.execute("SELECT images FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: continue
    try: ilist=json.loads(q['images'] or '[]')
    except: ilist=IMG_RE.findall(q['images'] or '')
    md=os.path.join(config.MEDIA_DIR,str(rid))
    for fn in ilist:
        p=os.path.join(md,fn)
        if not os.path.exists(p): continue
        h=hashlib.md5(open(p,'rb').read()).hexdigest()[:10]
        e=md5[h]; e['n']+=1; e['rids'].add(rid)
        if e['size'] is None: e['size']=os.path.getsize(p)
        ext=os.path.splitext(fn)[1].lower()
        e['dim']=ext if ext in ('.wmf','.emf') else e['dim']
print('== md5 跨rid复用（≥2 rid）==')
for h,e in sorted(md5.items(),key=lambda kv:-kv[1]['n']):
    if len(e['rids'])>=2:
        print(f"{h} n={e['n']:3d} rids={len(e['rids']):3d} {e['size']}B")
print('\n== 单rid md5 数量 ==', sum(1 for e in md5.values() if len(e['rids'])==1))
db.close()
