# -*- coding: utf-8 -*-
"""导出 D232 处置清单（逐题 + 逐卷汇总）"""
import csv, json, os, sqlite3, glob
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rids = sorted({int(r["卷id"]) for r in csv.DictReader(open(r"data\export\解析串题_整卷错位卷.csv", encoding="utf-8-sig"))})
bak = sorted(glob.glob(r"data\backup\解析错位整卷置空_*.json"))[-1]
old = {x["id"]: x for x in json.load(open(bak, encoding="utf-8"))}

rows = c.execute("""SELECT q.id qid, q.resource_id rid, r.name vol, q.seq, q.qtype,
                           LENGTH(COALESCE(q.answer,'')) alen
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE q.resource_id IN (%s) ORDER BY q.resource_id, q.seq""" % ",".join(map(str, rids))).fetchall()
p1 = r"data\export\解析错位_43卷逐题清单.csv"
with open(p1, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题ID", "卷ID", "卷名", "卷内序", "题型", "原解析字数", "处置", "原pickable"])
    for r in rows:
        o = old.get(r["qid"], {})
        w.writerow([r["qid"], r["rid"], r["vol"], r["seq"], r["qtype"],
                    len(o.get("analysis") or ""), "解析置空+标解析错位", o.get("pickable")])
p2 = r"data\export\解析错位_43卷汇总.csv"
with open(p2, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷ID", "卷名", "题数", "清空解析题数", "原可抽题数"])
    for rid in rids:
        qq = [r for r in rows if r["rid"] == rid]
        w.writerow([rid, qq[0]["vol"], len(qq),
                    sum(1 for r in qq if len((old.get(r["qid"], {}).get("analysis") or "")) > 0),
                    sum(1 for r in qq if old.get(r["qid"], {}).get("pickable") == 1)])
print("逐题 %d 行 → %s" % (len(rows), p1))
print("汇总 %d 卷 → %s" % (len(rids), p2))
