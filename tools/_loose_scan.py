# -*- coding: utf-8 -*-
import os, sqlite3, json, sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\jin\netclass\data\media"
loose=[x for x in os.listdir(p) if not x.isdigit() and os.path.isfile(os.path.join(p,x))]
size=sum(os.path.getsize(os.path.join(p,x)) for x in loose)
print("根目录散落文件 %d 个 %.1f MB" % (len(loose), size/1048576))
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur=con.cursor()
ref=set()
for (im,) in cur.execute("select images from questions where images is not null and images!='' and images!='[]'"):
    try: ref.update(os.path.basename(str(x)) for x in json.loads(im))
    except: pass
hit=[x for x in loose if x in ref]
print("其中被 questions.images 引用:", len(hit))
