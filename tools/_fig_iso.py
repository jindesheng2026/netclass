# -*- coding: utf-8 -*-
"""缺图隔离：强依赖图但全题无图标记的题，标 txt_bad=1 / txt_reason='缺图待补'

不猜图内容、不改题干；只做「摘下架 + 页面说明 + 出池」，将来补图可整批复位。
"""
import os, csv, json, time, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in os.sys.argv

rows = list(csv.DictReader(open(r"data\export\如图悬空_分级清单.csv", encoding="utf-8-sig")))
ids = [int(r["题id"]) for r in rows if r["依赖"] == "强"]

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
hit = []
for x in c.execute("SELECT id, pickable, txt_bad, txt_reason FROM questions WHERE id IN (%s) AND pickable=1"
                   % ",".join("?" * len(ids)), ids):
    hit.append({"id": x["id"], "pickable": x["pickable"], "txt_bad": x["txt_bad"], "txt_reason": x["txt_reason"]})
print("待隔离 %d 题（强依赖且当前在池）" % len(hit))
for x in hit[:5]:
    q = c.execute("SELECT stem FROM questions WHERE id=?", (x["id"],)).fetchone()
    print("  #%s %s" % (x["id"], (q["stem"] or "")[:60].replace("\n", " ")))
if not WRITE:
    print("（dry run，加 --write 落库）")
    raise SystemExit
p = r"data/backup/缺图隔离_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump(hit, open(p, "w", encoding="utf-8"), ensure_ascii=False)
c.executemany("UPDATE questions SET txt_bad=1, txt_reason='缺图待补', pickable=0 WHERE id=?",
              [(x["id"],) for x in hit])
c.commit()
print("落库 %d 条，备份 -> %s" % (len(hit), p))
print("复核 txt_bad=1 且 pickable=1：%s" % c.execute(
    "SELECT COUNT(*) FROM questions WHERE txt_bad=1 AND pickable=1").fetchone()[0])
