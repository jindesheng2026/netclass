# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
BRAND_CH=set('学而思培优')
def is_brand(line):
    s=line.strip(); rest=s.translate(str.maketrans('','','学而思培优　 '))
    return rest=='' and len(s)>=2 and any(c in s for c in '思培优')
def hdr(line):
    s=line.strip()
    if re.search(r'https?://|www\.',s): return 'url'
    if re.match(r'^\d{4}/\d{1,2}/\d{1,2}\s+\d{1,2}:\d{2}',s): return 'date'
    if re.match(r'^\d{1,2}/\d{1,2}$',s): return 'page'
    if re.search(r'(有限公司|股份有限公司|教育科技|信息技术有限)',s):
        if re.search(r'[，。；：？！、（）]',s) or len(s)>30: return None
        return 'comp'
    return None
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,stem FROM questions WHERE pickable=1").fetchall()
from collections import Counter
cats=Counter(); samples={}
for r in rows:
    for ln in (r['stem'] or '').split('\n'):
        b=is_brand(ln); h=hdr(ln)
        if b: cats['brand']+=1; samples.setdefault('brand',[]).append((r['id'],ln.strip()))
        elif h: cats[h]+=1; samples.setdefault(h,[]).append((r['id'],ln.strip()))
print(cats)
for k,v in samples.items():
    print('='*50,k,len(v))
    for x in v[:12]: print(' ',x)
db.close()
