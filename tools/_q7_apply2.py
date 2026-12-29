# -*- coding: utf-8 -*-
"""D240 执行（收紧判据版）：形态 A 裁图，形态 B 从题干摘标记。"""
import os, sys, re, json, shutil, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
from PIL import Image

IMG_RE = re.compile(r"【IMG:([^】]+)】")
DRY = "--dry" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
BK = os.path.join(r"data\backup", "q7_%s" % STAMP)
os.makedirs(BK, exist_ok=True)
os.makedirs(r"data\export", exist_ok=True)

items = json.load(open(r"data/_q7_reclass.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
meta = {}
for x in items:
    if x["rid"] not in meta:
        r = c.execute("SELECT name, subject, stage, grade FROM resources WHERE id=?", (x["rid"],)).fetchone()
        meta[x["rid"]] = dict(r) if r else {"name": "?", "subject": "", "stage": "", "grade": ""}

# ---------- A：裁图 ----------
a_rec = []
for x in items:
    if x["kind"] != "A":
        continue
    p = os.path.join(r"data\media", str(x["rid"]), x["fn"])
    if not os.path.exists(p):
        continue
    if not DRY:
        shutil.copy2(p, os.path.join(BK, "%s__%s" % (x["rid"], x["fn"])))
        im = Image.open(p)
        im = im.convert("RGB") if im.mode not in ("RGB", "L") else im
        im.crop((0, 0, x["w"], x["cut"])).save(p, format=("JPEG" if p.lower().endswith((".jpg", ".jpeg")) else "PNG"))
    a_rec.append(dict(x, newh=x["cut"]))
print("A 裁图 %d 张%s" % (len(a_rec), "（dry）" if DRY else "已落盘"))

# ---------- B：摘标记 ----------
b_img = {}
for x in items:
    if x["kind"] == "B":
        b_img.setdefault(x["qid"], {"rid": x["rid"], "fns": []})["fns"].append(x["fn"])

b_rec, emptied = [], []
for qid, info in b_img.items():
    q = c.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        continue
    old = q["stem"]
    new = old
    for fn in info["fns"]:
        new = new.replace("【IMG:%s】" % fn, "")
    new = re.sub(r"[ \t]+\n", "\n", new)
    new = re.sub(r"\n{3,}", "\n\n", new).strip()
    if new == old:
        continue
    if len(new) < 10:
        emptied.append({"qid": qid, "old": old})
        continue
    b_rec.append({"qid": qid, "rid": info["rid"], "fns": info["fns"], "old": old, "new": new})
    if not DRY:
        c.execute("UPDATE questions SET stem=? WHERE id=?", (new, qid))
print("B 摘标记 %d 题%s，摘后题干不足 10 字 %d 题（跳过）" % (len(b_rec), "（dry）" if DRY else "已落盘", len(emptied)))

if not DRY:
    c.commit()
with open(os.path.join(r"data\backup", "q7_%s_stem.json" % STAMP), "w", encoding="utf-8") as f:
    json.dump({"A": a_rec, "B": b_rec, "emptied": emptied}, f, ensure_ascii=False)

# ---------- 对比清单 ----------
rows = []
for x in a_rec:
    rows.append({"类型": "A裁图", "qid": x["qid"], "rid": x["rid"], "卷名": meta[x["rid"]]["name"],
                 "学科": meta[x["rid"]]["subject"], "图": x["fn"],
                 "原尺寸": "%dx%d" % (x["w"], x["h"]), "裁后": "%dx%d" % (x["w"], x["cut"]),
                 "裁切y": x["cut"], "红像素": x["red"]})
for x in b_rec:
    rows.append({"类型": "B摘图", "qid": x["qid"], "rid": x["rid"], "卷名": meta[x["rid"]]["name"],
                 "学科": meta[x["rid"]]["subject"], "图": "+".join(x["fns"]),
                 "原尺寸": "", "裁后": "", "裁切y": "",
                 "旧题干": x["old"][:300], "新题干": x["new"][:300]})

csvp = os.path.join(r"data\export", "题干图含答案_处置明细_%s.csv" % STAMP)
import csv
with open(csvp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=sorted({k for r in rows for k in r}))
    w.writeheader(); w.writerows(rows)
print("清单：%s（%d 行）" % (csvp, len(rows)))
if not DRY:
    print("备份目录：%s" % BK)
c.close()
