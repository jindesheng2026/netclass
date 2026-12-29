# -*- coding: utf-8 -*-
import sys, os, shutil, json, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
RID = 737896
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
src = os.path.join(MEDIA, str(RID)); bak = src + "_bak1951532"
if not os.path.exists(bak):
    shutil.copytree(src, bak); print("图已备份 ->", bak)

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
res = dict(c.execute("select * from resources where id=?", (RID,)).fetchone())
rows = [dict(r) for r in c.execute("select id,seq,stem,options,answer,analysis,images from questions where resource_id=? order by seq", (RID,))]
json.dump(rows, open(r"E:\jin\netclass\data\export\_bak737896.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("原题已备份，共", len(rows))
print("第 11 题原 stem:", repr(rows[10]["stem"][:150]) if len(rows) > 10 else "N/A")

import parser
st, qs, msg = parser.parse_resource(res)[:3]
print("重解析:", st, msg, "题数", len(qs))
print("第 11 题新 stem:", repr((qs[10]["stem"] or "")[:200]) if len(qs) > 10 else "N/A")
