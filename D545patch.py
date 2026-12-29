# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
def cls(s):
    s=s.strip()
    if not s: return None
    if re.match(r'^\d{1,2}\s*/\s*\d{1,3}$',s): return 'page'
    if re.search(r'(有限公司|股份有限公司|教育科技)',s) and not re.search(r'[，。；：？！、]',s) and len(s)<30: return 'comp'
    if re.search(r'关注公众号|公众号【|获取更多.{0,8}资料|获取更多中考备考|初中同步资料|更多深圳中考升学',s) and len(s)<50: return 'contact'
    return None
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,stem FROM questions WHERE pickable=1").fetchall()
from collections import Counter
cc=Counter(); ex={}
for r in rows:
    for ln in (r['stem'] or '').split('\n'):
        c=cls(ln)
        if c: cc[c]+=1; ex.setdefault(c,[]).append((r['id'],ln.strip()))
print(dict(cc))
for k,v in ex.items():
    print('='*40,k,len(v))
    for x in v[:8]: print(' ',x)
db.close()
