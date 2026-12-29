# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0, r"E:\jin\netclass")
import db
RID=731663
FOOT=re.compile(r"\s*页\s*\d?\.?\d?\s*认识方程\s*分层练习\s*[（(]\s*(学生|解析)版\s*[）)]\s*$")
FOOT2=re.compile(r"\s*页\s*5\.1\s*认识方程\s*分层练习\s*[（(](学生|解析)版[）)]")
rows=db.qall("select id,seq,stem,options,answer from questions where resource_id=? and pickable=1",(RID,))
fixes=[]
for r in rows:
    stem=r["stem"] or ""
    o=json.loads(r["options"] or "[]")
    ns=FOOT.sub("", stem).strip()
    no=[FOOT2.sub("",x).strip() for x in o]
    if ns!=stem or no!=o: fixes.append((r["id"], "strip_foot", ns, no))
# S1-6：选项挤在 stem
for fid,_,ns,no in list(fixes):
    pass
target=db.q1("select id,stem,options,qtype from questions where resource_id=? and seq=6 and pickable=1",(RID,))
if target and not json.loads(target["options"] or "[]"):
    m=re.match(r"(?s)^(.*?)\s*A．(.*?)B．(.*?)C．(.*?)D．(.*)$", target["stem"] or "")
    if m:
        fixes.append((target["id"], "opt_split", m.group(1).strip(), ["A．"+m.group(2).strip(),"B．"+m.group(3).strip(),"C．"+m.group(4).strip(),"D．"+m.group(5).strip()]))
# S2-8 答案乱码
t2=db.q1("select id,answer from questions where resource_id=? and seq=16 and pickable=1",(RID,))
if t2: fixes.append((t2["id"], "ans_fix", None, None))
for f in fixes: print(f[0], f[1], repr(f[2])[:60], "|", str(f[3])[:80])
print("共", len(fixes))
if "--apply" in sys.argv:
    with db.db() as conn:
        c=conn.cursor(); c.execute("PRAGMA busy_timeout=900000")
        for fid,k,ns,no in fixes:
            if k=="strip_foot":
                c.execute("update questions set stem=?, options=? where id=?",(ns, json.dumps(no,ensure_ascii=False), fid))
            elif k=="opt_split":
                c.execute("update questions set stem=?, options=?, qtype='choice' where id=?",(ns, json.dumps(no,ensure_ascii=False), fid))
            elif k=="ans_fix":
                c.execute("update questions set answer=? where id=?", ("x/4034+(x−2016)/2=1", fid))
    print("已落库", len(fixes))
