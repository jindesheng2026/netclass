# -*- coding: utf-8 -*-
"""D226 方案 1：把「空心公式」题隔离成 txt_bad，页面提示「公式残缺」，不参与组卷
用法：python tools\_hollow_iso.py            # dry run
      python tools\_hollow_iso.py --write
"""
import os, sys, json, datetime, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv
hits = json.load(open(r"data\_txtbad_scan.json", encoding="utf-8"))
targets = [h for h in hits if "空心公式" in (h.get("tags") or [])]
print("空心公式命中:", len(targets), "题 |", len({h["rid"] for h in targets}), "卷")

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
ids = [h["id"] for h in targets]
qmap = {}
for i in range(0, len(ids), 500):
    chunk = ids[i:i + 500]
    for r in c.execute("SELECT id, resource_id, seq, qtype, pickable, txt_bad, txt_reason, stem FROM questions WHERE id IN (%s)" % ",".join(map(str, chunk))):
        qmap[r["id"]] = dict(r)

miss = [i for i in ids if i not in qmap]
print("已不存在:", len(miss))
todo = [qmap[i] for i in ids if i in qmap and not qmap[i]["txt_bad"]]
print("待标 txt_bad:", len(todo))
print("  其中 pickable=1（会被组卷）:", sum(1 for q in todo if q["pickable"] == 1))
print("  其中 pickable=0（本来就不抽）:", sum(1 for q in todo if q["pickable"] == 0))
print("题型:", {t: sum(1 for q in todo if q["qtype"] == t) for t in {q["qtype"] for q in todo}})
for q in todo[:8]:
    print("  q%-9d 卷%-7d 题%-2d %-6s pick=%d | %s" % (q["id"], q["resource_id"], q["seq"], q["qtype"], q["pickable"], (q["stem"] or "").replace("\n", " / ")[:60]))

if not WRITE:
    print("\n[dry run] 加 --write 才落库")
    raise SystemExit

ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
bak = [{"qid": q["id"], "pickable_old": q["pickable"], "txt_bad_old": q["txt_bad"], "txt_reason_old": q["txt_reason"]} for q in todo]
bp = r"data\backup\空心公式隔离_%s.json" % ts
json.dump(bak, open(bp, "w", encoding="utf-8"), ensure_ascii=False)
with c:
    for q in todo:
        c.execute("UPDATE questions SET txt_bad=1, txt_reason=?, pickable=0 WHERE id=?", ("公式残缺", q["id"]))
bad = 0
for q in todo:
    row = c.execute("SELECT txt_bad, txt_reason, pickable FROM questions WHERE id=?", (q["id"],)).fetchone()
    if tuple(row) != (1, "公式残缺", 0):
        bad += 1
print("已写入", len(todo), "题，复核不一致", bad, "| 备份", bp)
print("全库 txt_bad=1:", c.execute("SELECT count(*) FROM questions WHERE txt_bad=1").fetchone()[0])
print("仍 pickable=1 的空心公式:", c.execute(
    "SELECT count(*) FROM questions WHERE txt_reason='公式残缺' AND pickable=1").fetchone()[0])
