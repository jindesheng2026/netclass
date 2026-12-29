"""①类定性：可补的已补，剩下 1157 条回原卷确认「答案位只有图片/空白」，改口径标签，
不再反复出现在「答案待补」清单里。pickable 本来就是 0，不进组卷。
"""
import sqlite3, os, csv, datetime, collections
DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\题库体检_修复留档.csv"
APPLY = "--apply" in __import__("sys").argv
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
base = "cond_reason='答案误抓题干，已清空待补' and trim(coalesce(answer,''))=''"
rows = c.execute("select id, resource_id from questions where " + base).fetchall()
print("待定性 %d 条 / %d 卷" % (len(rows), len(set(r["resource_id"] for r in rows))))
if not APPLY:
    print("[dry-run] 加 --apply")
    raise SystemExit
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("update questions set cond_reason='原卷答案仅图片，无文字可提' where " + base)
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([[r["id"], "定性:原卷答案仅图片", "答案误抓题干，已清空待补", "原卷答案仅图片，无文字可提", 1, ts]
                             for r in rows])
print("已定性 %d 条" % len(rows))
print("残留待补：", c.execute("select count(*) from questions where " + base).fetchone()[0])
