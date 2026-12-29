# -*- coding: utf-8 -*-
import csv, sqlite3, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
cnt = collections.Counter(); byext = collections.Counter()
for r in rows:
    e = c.execute("select ext from resources where id=?", (int(r["卷id"]),)).fetchone()[0]
    cnt[e] += 1
    byext[e] += 1
print("160 对按源文件类型:", dict(cnt))
pdfrows = [r for r in rows if c.execute("select ext from resources where id=?", (int(r["卷id"]),)).fetchone()[0] == ".pdf"]
print("PDF 类卷数", len(set(r["卷id"] for r in pdfrows)))
for r in pdfrows[:5]:
    qa = c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()
    print("\n 卷%s %s" % (r["卷id"], (r["卷名"] or "")[:24]))
    print("  A:", repr((qa[0] or "")[:130]))
    print("  B:", repr((c.execute("select stem from questions where id=?", (int(r["后题id"]),)).fetchone()[0] or "")[:80]))
