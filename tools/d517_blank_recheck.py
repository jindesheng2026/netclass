# -*- coding: utf-8 -*-
"""对齐 24v 既有 blank 快照，回连当前在池题，统计仍被引用的纯白/极淡图与题。dry。"""
import sqlite3, os, json, csv, collections

ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:%s\data\app.db?mode=ro" % ROOT, uri=True)
con.row_factory = sqlite3.Row

hits = json.load(open(os.path.join(ROOT, "data", "_blank_imgs.json"), encoding="utf-8"))
# path -> kind；path 形如 data/media/<rid>/<fn>
hit_map = {}
for o in hits:
    rel = o["path"].replace("\\", "/")
    fn = os.path.basename(rel)
    rid = rel.split("/")[-2]
    hit_map[(rid, fn)] = o["kind"]

# 建立 fn -> qid 反查（在池）
ref = collections.defaultdict(list)
for r in con.execute("SELECT id,resource_id,stem,options,images,qtype,pickable FROM questions WHERE pickable=1"):
    try: imgs = json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in imgs:
        ref[(str(r["resource_id"]), fn)].append(r["id"])

still = {"blank": [], "faint": []}
for (rid, fn), kind in hit_map.items():
    qids = ref.get((rid, fn), [])
    if qids:
        still[kind].append((qids[0], rid, fn, kind))

for k in ("blank", "faint"):
    qids = set(x[0] for x in still[k])
    print("%s: 被在池引用图 %d 张 / 题 %d" % (k, len(still[k]), len(qids)))

os.makedirs(os.path.join(ROOT, "data", "export"), exist_ok=True)
with open(os.path.join(ROOT, "data", "export", "d517_blank_recheck.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "fn", "kind"])
    for k in ("blank", "faint"):
        for qid, rid, fn, kind in still[k]:
            w.writerow([qid, rid, fn, kind])

# blank 抽样回库看题干主体是否依赖该图
blank_q = list({x[0] for x in still["blank"]})
print("\nblank 在池题抽样 15：")
for qid in blank_q[:15]:
    r = con.execute("SELECT id,resource_id,stem,answer,analysis,images FROM questions WHERE id=?", (qid,)).fetchone()
    print("#%d rid=%s | %s" % (qid, r["resource_id"], (r["stem"] or "").replace("\n", " ")[:50]))
con.close()
