# -*- coding: utf-8 -*-
import sys, os, json, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
RID = 737896
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
res = dict(c.execute("select * from resources where id=?", (RID,)).fetchone())
old = {r["seq"]: dict(r) for r in c.execute("select id,seq,stem,options,answer,analysis,images from questions where resource_id=?", (RID,))}
import parser
st, qs, msg = parser.parse_resource(res)[:3]
chg = 0
for q in qs:
    s = q.get("seq"); o = old.get(s)
    if not o:
        print("!! 新题无对应 seq", s); continue
    imgs = q.get("images") or []
    ex = json.loads(o["images"]) if o["images"] else []
    ang = any(not os.path.exists(os.path.join(r"E:\jin\netclass\data\media", str(RID), f)) for f in imgs)
    same = (q.get("stem") == o["stem"])
    if same and sorted(imgs) == sorted(ex):
        continue
    c.execute("update questions set stem=?, options=?, answer=?, analysis=?, images=? where id=?",
              (q.get("stem"), json.dumps(q.get("options") or [], ensure_ascii=False),
               q.get("answer"), q.get("analysis"), json.dumps(imgs, ensure_ascii=False), o["id"]))
    chg += 1
    print("seq %-2d 更新 | 图变化 %s -> %s | 缺图 %s" % (s, len(ex), len(imgs), ang))
c.commit()
print("更新题数", chg)
r = c.execute("select id,stem from questions where id=1951532").fetchone()
print("\n== 回写后 #1951532 ==")
print(r[1])
