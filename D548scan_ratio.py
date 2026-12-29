# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
from PIL import Image
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id,qtype,stem,options,images FROM questions WHERE pickable=1 AND options LIKE '%【IMG:%'").fetchall()
longshot=[]; square=0; missing=0
for r in rows:
    opts=r['options'] or ''
    imgs=json.loads(r['images'] or '[]')
    # options 里引用的图
    opt_imgs=re.findall(r'【IMG:([^】]+)】',opts)
    stem_imgs=set(re.findall(r'【IMG:([^】]+)】',r['stem'] or ''))
    for fn in opt_imgs:
        if fn in stem_imgs: continue
        p=os.path.join(MEDIA,str(r['resource_id']),fn)
        if not os.path.exists(p): missing+=1; continue
        try:
            w,h=Image.open(p).size
        except Exception: missing+=1; continue
        ratio=w/h
        if ratio>=2.2:
            longshot.append((r['id'],r['resource_id'],fn,w,h,round(ratio,2)))
        else: square+=1
print('选项挂图候选题:',len(rows),' 方形/小图:',square,' 宽长条截图候选:',len(longshot),' 缺图:',missing)
for x in longshot[:40]: print('  #%d rid%s %s %dx%d ratio=%s'%x)
db.close()
