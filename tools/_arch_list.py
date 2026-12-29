# -*- coding: utf-8 -*-
"""出「文件归档与年级不符」清单（只读）：卷名 / 现有路径 / 建议目录"""
import os, re, csv, sys, sqlite3, collections
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import stage_guess

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = []
for r in c.execute("SELECT id, name, path, stage, grade, subject, unit, category FROM resources"):
    g = stage_guess.GRADE_STAGE.get(r["grade"] or "", "")
    if not g:
        continue
    parts = [p for p in re.split(r"[\\/]", r["path"] or "") if p]
    dirs = [p for p in parts if p in ("小学", "初中", "高中")]
    dseg = dirs[0] if dirs else ""
    if not dseg or dseg == g:
        continue
    # 建议目录：学段 \ 年级 \ 学科（放在当前卷所在资料库根下）
    sug = "%s\\%s\\%s" % (g, r["grade"], r["subject"] or "")
    rows.append({
        "卷id": r["id"], "卷名": r["name"], "学段": r["stage"], "年级": r["grade"],
        "学科": r["subject"] or "", "册/单元": r["unit"] or "", "类型": r["category"] or "",
        "现有目录学段": dseg or "（无）", "建议目录": sug, "现有路径": r["path"],
    })

rows.sort(key=lambda x: (x["现有目录学段"], x["年级"], x["学科"]))
p = r"data\export\归档错_清单.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
    w.writeheader(); w.writerows(rows)
print("清单 %d 卷 -> %s" % (len(rows), p))
by = collections.Counter((x["现有目录学段"], x["年级"]) for x in rows)
for k, v in by.most_common(12):
    print("  目录%s -> 应为%s：%d 卷" % (k[0], k[1], v))
