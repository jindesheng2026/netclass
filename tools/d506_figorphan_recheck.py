# -*- coding: utf-8 -*-
"""d506 fig_orphan 旧标合并口径复核（只读 dry）
refs = stem+options+analysis 合并引用；reg = images 数组。
分类：
 A 误报引用在：refs 非空且 refs 全落地、reg 全落地
 C 冗余登记：refs 空、reg 全落地（图挂着但本题未用）
 B 真缺图：refs 中有未落地
 D 登记脏：reg 中有未落地（refs 落地）
 E 双空：refs 空且 reg 空
"""
import sqlite3, re, os, json, sys, csv, collections

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
IMG_RE = re.compile(r"【IMG:([^】]+)】")
OUT = r"E:\jin\netclass\data\export"

def land(rid, fn):
    return os.path.exists(os.path.join(MEDIA, str(rid), fn))

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
qids = [x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE flag='fig_orphan'")]
print("fig_orphan 标记:", len(qids))

buck = collections.Counter()
rows = {k: [] for k in ("A", "B", "C", "D", "E")}
for i in range(0, len(qids), 900):
    b = qids[i:i+900]; ph = ",".join("?"*len(b))
    for r in con.execute(
        f"SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE id IN ({ph})", b):
        qid, rid, st, op, an, imgs = r
        refs = IMG_RE.findall((st or "") + (op or "") + (an or ""))
        try:
            reg = json.loads(imgs or "[]")
        except Exception:
            reg = []
        ref_miss = [f for f in refs if not land(rid, f)]
        reg_miss = [f for f in reg if not land(rid, f)]
        if refs and reg and not ref_miss and not reg_miss:
            k = "A"
        elif refs and ref_miss:
            k = "B"
        elif not refs and reg and not reg_miss:
            k = "C"
        elif reg and reg_miss:
            k = "D"
        elif not refs and not reg:
            k = "E"
        else:
            k = "D"
        buck[k] += 1
        rows[k].append((qid, rid, len(refs), len(ref_miss), len(reg), len(reg_miss)))

for k in "ABCDE":
    print(k, buck[k])
for k in "ABCDE":
    if rows[k]:
        with open(os.path.join(OUT, f"d506_figorphan_{k}.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(["qid", "rid", "refs", "ref_miss", "reg", "reg_miss"])
            w.writerows(rows[k])
con.close()
print("done")
