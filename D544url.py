# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,stem FROM questions WHERE pickable=1").fetchall()
sig={'wx':r'微信|公众号|扫码|二维码','qq':r'QQ|qq群|QQ群','tel':r'1[3-9]\d{9}','web':r'www\.|https?://','tel_lab':r'联系电话|电话[:：]'}
buckets={k:[] for k in sig}
for r in rows:
    stem=r['stem'] or ''
    for k,p in sig.items():
        if re.search(p,stem): buckets[k].append(r); break
for k,v in buckets.items():
    print('='*50,k,len(v))
    for r in v[:3]: print(f"#{r['id']}",repr((r['stem'] or '')[:90]))
db.close()
