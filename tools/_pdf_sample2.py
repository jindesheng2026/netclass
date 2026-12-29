import sqlite3, csv, sys, json, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\_pdf_emptyop2_20261206.csv",encoding="utf-8-sig")))
choice=[r for r in rows if r["题型"]=="choice"]
print("选择型命中 %d 条，全部列出：" % len(choice))
for r in choice:
    q=con.execute("select stem,options,answer from questions where id=?",(int(r["题号"]),)).fetchone()
    print("#%s [%s|%s] %s" % (r["题号"], r["学科"], r["判据"], (q["stem"] or "")[:130].replace("\n"," / ")))
    print("    选项:", (q["options"] or "")[:180], " 答案:", q["answer"])
print("\n=== 随机 10 条（全命中集）===")
for r in random.sample(rows,10):
    q=con.execute("select stem from questions where id=?",(int(r["题号"]),)).fetchone()
    print("#%s [%s|%s|%s] %s" % (r["题号"], r["题型"], r["学科"], r["判据"], (q["stem"] or "")[:180].replace("\n"," / ")))
