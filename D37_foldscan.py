# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, csv, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
from PIL import Image
FIGK=('折叠','纸带','折痕','图①','图②','图③','图1','图2','图3','沿 EF','沿GE','沿 GE')
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
# 在池题: 未出池(question_count/pickable 口径先取全量, 护栏排除)
EX={1203066,1202862,1048129,143400,807060}
rows=con.execute("SELECT id,resource_id,stem,images FROM questions WHERE stem LIKE '%折叠%' OR stem LIKE '%纸带%' OR stem LIKE '%折痕%'").fetchall()
out=[]
for r in rows:
    if r['id'] in EX: continue
    imgs=json.loads(r['images'] or '[]')
    if not imgs: continue
    stem=r['stem'] or ''
    if not any(k in stem for k in FIGK): continue
    rid=r['resource_id']
    for fn in imgs:
        p=os.path.join(config.MEDIA_DIR,str(rid),fn)
        if not os.path.exists(p): continue
        try:
            with Image.open(p) as im: w,h=im.size
        except Exception: continue
        asp=w/float(h)
        # 宽扁且高>=80 的折叠示意候选
        if asp>=2.5 and h>=80:
            out.append((r['id'],rid,fn,w,h,round(asp,2),stem[:50].replace('\n',' ')))
print('折叠纸带宽扁高>=80 候选:',len(out),'题/图')
with open(os.path.join(ROOT,'scratch','D37','D37_fold_cand.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','fn','w','h','asp','stem'])
    w.writerows(out)
con.close()
