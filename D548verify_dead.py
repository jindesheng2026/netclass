# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
idx=collections.defaultdict(list)
for rid in os.listdir(MEDIA):
    d=os.path.join(MEDIA,rid)
    if not os.path.isdir(d): continue
    for fn in os.listdir(d): idx[fn].append(rid)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,analysis,images FROM questions WHERE pickable=1").fetchall()
residual=0; q=0
for r in rows:
    try: imgs=set(json.loads(r['images'] or '[]'))
    except: imgs=set()
    miss=[fn for fn in re.findall(r'【IMG:([^】]+)】',r['analysis'] or '') if fn not in imgs and fn not in idx]
    if miss: residual+=len(miss); q+=1
print('残留全库不存在死链:',residual,'处 /',q,'题')
# 抽查落盘题
for qid in (197434,457172,457232):
    r=db.execute('SELECT analysis,images FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*40,f"#{qid}",'IMG残留' if re.search(r'【IMG:',r['analysis']) else '无IMG残留','images=',r['images'])
db.close()
