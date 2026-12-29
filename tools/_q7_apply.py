# -*- coding: utf-8 -*-
"""D240 执行：形态 A 裁图、形态 B 从题干摘图。先 --dry 只看数，再落盘。"""
import os, sys, re, json, glob, shutil, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
from PIL import Image

IMG_RE = re.compile(r"【IMG:([^】]+)】")
DRY = "--dry" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
BK = os.path.join(r"data\backup", "q7_%s" % STAMP)
os.makedirs(BK, exist_ok=True)

hits = []
for p in glob.glob(r"data/_q7_hits_*.jsonl"):
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                hits.append(json.loads(line))
print("命中记录 %d 条" % len(hits))

# 同一张图可能在多题里被引用；裁图按 (rid,fn) 去重，摘标记按 (qid,fn) 逐题
byimg = {}
for h in hits:
    byimg.setdefault((h["rid"], h["fn"]), h)
print("涉及不同图 %d 张，题 %d 道" % (len(byimg), len({(h["qid"]) for h in hits})))
print("A 类图 %d，B 类图 %d" % (sum(1 for k, v in byimg.items() if v["kind"] == "A"),
                              sum(1 for k, v in byimg.items() if v["kind"] == "B")))

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

# ---- 形态 A：裁图 ----
a_ok = a_skip = 0
for (rid, fn), h in sorted(byimg.items()):
    if h["kind"] != "A":
        continue
    p = os.path.join(r"data\media", str(rid), fn)
    if not os.path.exists(p):
        a_skip += 1; continue
    if DRY:
        a_ok += 1; continue
    shutil.copy2(p, os.path.join(BK, "%s_%s" % (rid, fn)))
    im = Image.open(p).convert("RGB")
    im.crop((0, 0, im.width, h["cut"])).save(p, format="PNG")
    a_ok += 1
print("A 裁图：%d 张已处理，%d 张缺文件" % (a_ok, a_skip))

# ---- 形态 B：从题干摘标记 ----
b_rows = {}
for h in hits:
    if h["kind"] == "B":
        b_rows.setdefault(h["qid"], {"rid": h["rid"], "fns": set()})["fns"].add(h["fn"])

changed, emptied, logged = 0, 0, []
for qid, info in b_rows.items():
    q = c.execute("SELECT stem, images, resource_id FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        continue
    stem = q["stem"]
    new = stem
    for fn in info["fns"]:
        new = new.replace("【IMG:%s】" % fn, "")
    new = re.sub(r"\n{3,}", "\n\n", new).strip()
    if new == stem:
        continue
    if len(re.sub(r"【IMG:[^】]+】", "", new).strip()) < 10:
        emptied += 1
        continue
    logged.append({"qid": qid, "rid": q["resource_id"], "fns": sorted(info["fns"]),
                   "old": stem, "new": new})
    changed += 1
    if not DRY:
        c.execute("UPDATE questions SET stem=? WHERE id=?", (new, qid))

print("B 摘图：%d 题已改，%d 题摘完题干不足 10 字（跳过）" % (changed, emptied))

with open(os.path.join(r"data\export" if os.path.isdir(r"data\export") else "data",
                       "题干图含答案_%s%s.json" % ("dry_", STAMP) if DRY else STAMP),
          "w", encoding="utf-8") as f:
    json.dump(logged, f, ensure_ascii=False, indent=1)
if not DRY:
    c.commit()
    print("备份目录：%s" % BK)
c.close()
