import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for r in c.execute("SELECT id,seq,qtype,pickable,has_answer,txt_bad,cond_bad,sub,LENGTH(stem) l,answer FROM questions WHERE resource_id=8001 ORDER BY seq"):
    print("#%-8s seq=%-3s %-6s pick=%-2s ans=%-2s tb=%s cb=%s sub=%s len=%s | %s" % (r["id"], r["seq"], r["qtype"], r["pickable"], r["has_answer"], r["txt_bad"], r["cond_bad"], r["sub"], r["l"], (r["answer"] or "")[:10]))
print("卷状态:", dict(c.execute("SELECT parse_status, internal_only, category, dup_of, subject, stage, grade FROM resources WHERE id=8001").fetchone()))
