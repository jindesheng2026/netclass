import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
ids=json.load(open(r"E:\jin\netclass\data\export\表格分隔行_20261214.json"))
pat=re.compile(r"^\s*\|\s*-{3,}[^\n]*$", re.M)
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _r14_sep_bak")
    conn.execute("create table _r14_sep_bak as select * from questions where id in (%s)"%",".join(str(i) for i in ids))
    n=0
    for qid in ids:
        s=db.q1("select stem from questions where id=?",(qid,))["stem"]
        ns=pat.sub("",s)
        ns=re.sub(r"\n{3,}","\n\n",ns).strip()
        if ns!=s:
            conn.execute("update questions set stem=? where id=?",(ns,qid)); n+=1
    conn.commit()
print("清理分隔行:",n,"/",len(ids))
