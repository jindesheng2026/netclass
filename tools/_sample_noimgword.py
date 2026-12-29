# -*- coding: utf-8 -*-
"""抽样：题干/解析带图、不含「如图」、图 120-299 宽的题，看新规则把它们放成多大"""
import sqlite3, json, os, struct, random
MEDIA = r"E:\jin\netclass\data\media"
def png_size(fp):
    try:
        with open(fp,'rb') as f: head=f.read(24)
        if head[:8]!=b'\x89PNG\r\n\x1a\n': return None
        return struct.unpack('>II', head[16:24])
    except Exception: return None
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows = con.execute("""select id, resource_id rid, stem, images from questions
  where pickable=1 and coalesce(images,'') not in ('','[]') and instr(stem,'如图')=0
  order by random() limit 400""").fetchall()
out=[]
for r in rows:
    try: imgs=json.loads(r['images'])
    except Exception: continue
    sizes=[]
    for x in imgs:
        fn=os.path.basename(x if isinstance(x,str) else (x.get('path') or ''))
        fp=os.path.join(MEDIA,str(r['rid']),fn)
        wh=png_size(fp)
        if wh: sizes.append(wh)
    if not sizes: continue
    w,h=max(sizes,key=lambda t:t[0]*t[1])
    if 120<=w<300 and h>=80 and h/float(w)>=0.35:
        out.append((r['id'],r['rid'],w,h,(r['stem'] or '')[:70].replace("\n"," ")))
    if len(out)>=6: break
print("抽样:", len(out))
for x in out: print("  #%s rid=%s %dx%d %s" % x)
con.close()
