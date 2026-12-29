import sys; sys.path.insert(0,".")
import db, qa
with db.db() as conn:
    n = qa.seed(conn)
print("seed", n)
rows = db.qall("select code,name,flag,sev,gate,py_filter,status from issue_registry order by code")
print("注册规则", len(rows))
for r in rows:
    line = "%-8s flag=%-2s sev=%-2s gate=%-2s %-24s %s" % (r["code"], r["flag"] or "", r["sev"] or "", r["gate"] or "", (r["name"] or "")[:24], (r["py_filter"] or ""))
    print(line)
