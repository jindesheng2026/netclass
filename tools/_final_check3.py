"""三类清除最终核账"""
import sqlite3, csv, collections, os
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

qids = []
with open(r"E:\jin\netclass\data\export\题库体检_修复留档.csv", encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row and row[1].startswith("回原卷补答案"):
            qids.append(int(row[0]))
qids = sorted(set(qids))
ph = ",".join("?" * len(qids))
print("① 补答案 %d 条，现在 pickable=1 的 %d 条" %
      (len(qids), c.execute("select count(*) from questions where id in (%s) and pickable=1" % ph, qids).fetchone()[0]))

for label, sql in [
    ("待补(答案误抓题干)", "select count(*) from questions where cond_reason='答案误抓题干，已清空待补'"),
    ("答案仅图片(新口径)", "select count(*) from questions where cond_reason='原卷答案仅图片，无文字可提'"),
    ("stem 双空格", "select count(*) from questions where stem like '%  %'"),
    ("answer 双空格", "select count(*) from questions where answer like '%  %'"),
    ("全库可挑", "select count(*) from questions where pickable=1"),
    ("全库有答案", "select count(*) from questions where has_answer=1"),
    ("全库题量", "select count(*) from questions"),
]:
    print("%-20s %d" % (label, c.execute(sql).fetchone()[0]))

print("\n留档行数：")
n = 0; k = collections.Counter()
with open(r"E:\jin\netclass\data\export\题库体检_修复留档.csv", encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row:
            n += 1; k[row[1].split("(")[0].split(":")[0]] += 1
print("  共 %d 行 %s" % (n, k.most_common(6)))
