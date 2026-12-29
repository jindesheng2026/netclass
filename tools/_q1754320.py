# -*- coding: utf-8 -*-
import sqlite3, json, os
from PIL import Image
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
r = con.execute("""select q.*, r.subject s, r.name nm, r.path p from questions q join resources r on r.id=q.resource_id
  where q.id=1754320""").fetchone()
if not r:
    print("题不存在"); raise SystemExit
for k in ('id','resource_id','seq','qtype','answer','has_answer','pickable','cond_bad','cond_reason','opts_bad','kp'):
    print(k, '=', r[k])
print("stem:", (r['stem'] or '')[:400])
print("options:", (r['options'] or '')[:300])
print("images:", r['images'])
print("analysis前120:", (r['analysis'] or '')[:120])
print("卷:", r['nm'], '|', r['p'], '|', r['s'])
imgs = json.loads(r['images'] or '[]')
print("\n图片文件：")
for x in imgs:
    n = x if isinstance(x, str) else (x.get('path') or x.get('f') or x.get('name'))
    fp = n if os.path.isabs(n) else os.path.join(r"E:\jin\netclass", n)
    if not os.path.exists(fp):
        fp = os.path.join(r"E:\jin\netclass\data\media", str(r['resource_id']), os.path.basename(n))
    if os.path.exists(fp):
        im = Image.open(fp)
        print("  %s  %dx%d  %.1f KB  %s" % (n, im.width, im.height, os.path.getsize(fp)/1024.0, "小" if max(im.size)<80 else ""))
    else:
        print("  %s  [缺失] -> %s" % (n, fp))
con.close()
