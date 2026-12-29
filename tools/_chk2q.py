# -*- coding: utf-8 -*-
import sqlite3, json, os, requests, re
from PIL import Image
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
s = requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for qid in (1740362, 1754879):
    r = con.execute("""select q.id,q.resource_id rid,q.qtype,q.stem,q.images,q.pickable,r.name nm
      from questions q join resources r on r.id=q.resource_id where q.id=?""", (qid,)).fetchone()
    if not r: print(qid, "不存在"); continue
    print("="*70)
    print("#%s rid=%s [%s] pickable=%s" % (qid, r['rid'], r['qtype'], r['pickable']))
    print("stem:", (r['stem'] or '')[:260].replace("\n"," ⏎ "))
    print("images:", r['images'])
    try: imgs = json.loads(r['images'])
    except Exception: imgs = []
    for x in imgs:
        fn = os.path.basename(x if isinstance(x,str) else (x.get('path') or ''))
        fp = os.path.join(r"E:\jin\netclass\data\media", str(r['rid']), fn)
        if os.path.exists(fp):
            im = Image.open(fp); print("   图 %s %dx%d %.1f KB" % (fn, im.width, im.height, os.path.getsize(fp)/1024.0))
        else:
            print("   图 %s 不存在" % fn)
    h = s.get("http://127.0.0.1:8000/q/%d" % qid, timeout=30).text
    for m in re.finditer(r'<img[^>]*>', h):
        if 'q-img' in m.group(0): print("   HTML:", m.group(0))
con.close()
