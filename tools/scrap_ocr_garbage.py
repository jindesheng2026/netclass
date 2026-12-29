"""双空格里读不通的（OCR 乱码，汉字连续段极短）判 cond_bad，不进组卷。
判据：连续汉字段平均长度 < 2.0 且 汉字占比 < 0.35 —— 正常题干不会这么碎。
"""
import sqlite3, re, os, sys, csv, datetime
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
# 本轮动过双空格的题
ids = []
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row and row[1].startswith("双空格"):
            ids.append(int(row[0]))
print("本轮动过的双空格题 %d" % len(set(ids)))
ids = list(set(ids))
ph = ",".join("?" * len(ids))
rows = c.execute("select id, stem from questions where id in (%s)" % ph, ids).fetchall() if ids else []

bad = []
for r in rows:
    s = r["stem"] or ""
    runs = re.findall(r"[\u4e00-\u9fa5]+", s)
    if not runs:
        continue
    avg = sum(len(x) for x in runs) / len(runs)
    ratio = len(re.findall(r"[\u4e00-\u9fa5]", s)) / max(len(s), 1)
    if avg < 2.0 and ratio < 0.35:
        bad.append(r)
print("读不通判废 %d 条" % len(bad))
for r in bad[:10]:
    print("  #%s | %s" % (r["id"], (r["stem"] or "")[:80].replace("\n", "⏎")))
if not APPLY:
    print("[dry-run] 加 --apply")
    raise SystemExit
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for r in bad:
    c.execute("update questions set cond_bad=1, pickable=0, cond_reason=? where id=?",
              ("题干 OCR 乱码，读不通", r["id"]))
    log.append([r["id"], "判废:题干OCR乱码", (r["stem"] or "")[:200], "", 1, ts])
c.commit()
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已判废 %d 条" % len(log))
