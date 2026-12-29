import sqlite3, sys, re
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
pats=[("知识点汇总类", r"知识点|公式大全|公式汇总|知识清单|思维导图|考点总结|复习提纲"),
      ("口算卡类", r"计算小超市|口算|速算|天天练"),
      ("目录/答案页", r"目录|答案|解析册|参考答案")]
for name,p in pats:
    rows=con.execute("select id,name,subject,question_count from resources where name regexp ?", (p,)).fetchall() if False else []
print("（sqlite 无 regexp，改 Python 过滤）")
rows=con.execute("select id,name,subject,question_count from resources").fetchall()
for name,p in pats:
    rx=re.compile(p); sel=[r for r in rows if rx.search(r[1] or "")]
    print("%s: %d 卷 / %d 题" % (name, len(sel), sum(r[3] or 0 for r in sel)))
    for r in sel[:5]: print("    %s [%s] %d题" % (r[1][:40], r[2], r[3] or 0))
