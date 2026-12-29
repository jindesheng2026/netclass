"""①类收尾核账：剩余待补的 pickable 分布 / 卷数 / 是否真的无文字答案"""
import sqlite3, re, collections
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
base = "cond_reason='答案误抓题干，已清空待补' and trim(coalesce(answer,''))=''"
rows = c.execute("select q.id, q.resource_id rid, q.qtype, q.stem, q.pickable, r.ext from questions q "
                 "join resources r on q.resource_id=r.id where " + base).fetchall()
print("剩余待补 %d 条 / %d 卷" % (len(rows), len(set(r["rid"] for r in rows))))
print("pickable:", collections.Counter(r["pickable"] for r in rows).most_common())
print("ext:", collections.Counter(r["ext"] for r in rows).most_common())
print("题型:", collections.Counter(r["qtype"] for r in rows).most_common())

# 已补的（cond_reason 被清空且本轮留档过的）
print("\n本轮留档行数：")
import csv, os
p = r"E:\jin\netclass\data\export\题库体检_修复留档.csv"
n = 0
kinds = collections.Counter()
with open(p, encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row and row[1].startswith(("回原卷补答案", "双空格", "空格清理", "判废")):
            n += 1
            kinds[row[1].split("(")[0].split(":")[0]] += 1
print("  %d 行 %s" % (n, kinds.most_common()))

# 答案里混进竖排单字噪声（课堂/多媒体之类）
bad = c.execute("""select id, answer from questions where answer glob '*堂（?*' or answer glob '*课（?*'
    or answer glob '*媒（?*' or answer glob '*分（?*'""").fetchall()
print("\n答案混竖排单字：%d" % len(bad))
for r in bad[:5]:
    print("  #%s %s" % (r["id"], (r["answer"] or "")[:60]))
