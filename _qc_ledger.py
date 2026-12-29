# -*- coding: utf-8 -*-
"""生成统一质检总台账"""
import sys, os, json, csv
sys.path.insert(0, r"E:\jin\netclass")
import db, qc_rules

OUT = r"E:\jin\netclass\data\export"
full = json.load(open(os.path.join(OUT, "qc_scan_full.json"), encoding="utf-8"))
ver_p = os.path.join(OUT, "qc_scan_verify.json")
ver = json.load(open(ver_p, encoding="utf-8")) if os.path.exists(ver_p) else {"stat": {}, "scanned": 0}

# 备份表行数
bak = {}
with db.db() as conn:
    names = [r[0] for r in conn.execute("select name from sqlite_master where type='table' and name like '_qc_%_bak'")]
    for n in names:
        bak[n[4:-4]] = conn.execute("select count(*) from %s" % n).fetchone()[0]

rows = []
for code, name, group, sev, kind, fn, src in qc_rules.RULES:
    first = full["stat"].get(code, 0)
    now = ver["stat"].get(code, 0)
    act = ""
    if first and kind == "out":
        act = "出池（pickable=0, txt_bad=1）"
    elif first and kind == "type":
        act = "改 qtype"
    elif first and kind == "auto":
        act = "字段级修复"
    elif first:
        act = "打标观察"
    else:
        act = "—"
    rows.append([code, name, group, sev, kind, first, now, act, bak.get(code, 0), src])

p = os.path.join(OUT, "统一质检_全库_20261214.csv")
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["规则", "名称", "组", "严重度", "处置类型", "首扫命中", "复核命中", "处置", "备份行数", "来源"])
    w.writerows(rows)
print("写出", p, len(rows), "行")
print("首扫 %d 题 / 复核 %d 题" % (full["scanned"], ver["scanned"]))
tot1 = sum(full["stat"].values()); tot2 = sum(ver["stat"].values())
print("命中合计：首扫 %d → 复核 %d" % (tot1, tot2))
for r in rows:
    if r[5] or r[6]:
        print("%-4s %-18s 首扫%6d 复核%6d 备份%5d %s" % (r[0], r[1], r[5], r[6], r[8], r[7]))
