# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
BRAND_CH=set('学而思培优')
def is_brand(line):
    s=line.strip(); rest=s.translate(str.maketrans('','','学而思培优　 '))
    return rest=='' and len(s)>=2 and any(c in s for c in '思培优')
def is_header(line):
    s=line.strip()
    if re.search(r'https?://|www\.',s): return 'url'
    if re.match(r'^\d{4}/\d{1,2}/\d{1,2}\s+\d{1,2}:\d{2}',s): return 'date'
    if re.match(r'^\d{1,2}/\d{1,2}$',s): return 'page'
    if re.search(r'(有限公司|股份有限公司|教育科技|信息技术有限)',s): return 'comp'
    return None
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [141638,587367,588901]:
    r=db.execute("SELECT stem FROM questions WHERE id=?",(q,)).fetchone()
    print('='*60,f"#{q}")
    for ln in (r['stem'] or '').split('\n'):
        h=is_header(ln) or ('brand' if is_brand(ln) else '')
        if h: print(f"  [{h}] {ln[:70]}")
db.close()
