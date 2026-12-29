import sys, re; sys.path.insert(0,r"E:\jin\netclass")
import db
MARKS=["【分析】","【详解】","【答案】","【点睛】","【点评】","【解答】","【解析】"]
with db.db() as conn:
    c=conn.cursor(); c.execute("PRAGMA busy_timeout=900000")
    rows=c.execute("select id,seq,stem,length(stem) from questions where resource_id=737469 and pickable=1 order by seq").fetchall()
    for qid,seq,st,ln in rows:
        cut=None
        for m in MARKS:
            i=st.find(m)
            if i>=8 and (cut is None or i<cut): cut=i
        if cut:
            newst=st[:cut].strip()
            c.execute("update questions set stem=? where id=?",(newst,qid))
            print("seq%-3s %-6s 截 %4d→%4d | %s" % (seq,qid,ln,len(newst),re.sub(r"\s+"," ",newst)[:60]))
    print()
    for qid,seq,st in c.execute("select id,seq,stem from questions where resource_id=737469 and pickable=1 order by seq").fetchall():
        print("%-3s %s" % (seq, re.sub(r"\s+"," ",st)[:100]))
