import sqlite3, re, sys, json, csv
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
FW=re.compile(r'(?:^|[\s，。；：、（(）)])[＋－×÷]\s*(?:[＝=]|$)|[＋－×÷]\s*[＝=]')
BAD_OPT=re.compile(r'^[\s＋－×÷＝=]+$')
BLANK=re.compile(r'填|□|＿|_{2,}|[（(]\s*[）)]|画√|打√|画○|打○')
rows=con.execute("""select q.id,q.qtype,q.stem,q.options,r.subject,r.ext from questions q
 join resources r on q.resource_id=r.id where q.pickable=1""").fetchall()
hit=[]
for r in rows:
    st=r["stem"] or ""; ops=json.loads(r["options"] or "[]"); ot=" ".join(ops)
    if BLANK.search(st) or BLANK.search(ot): continue
    why=[]
    if FW.search(st): why.append("题干全角缺项")
    if any(BAD_OPT.match(o) and len(o.strip())<=8 for o in ops): why.append("选项只剩运算符")
    if why: hit.append((r["id"],r["subject"],r["qtype"],r["ext"],"/".join(why),st))
from collections import Counter
print("全库命中:", len(hit))
for k,v in Counter((h[1],h[4]) for h in hit).most_common(): print("  ", k, v)
print("\n非数理化样例:")
n=0
for h in hit:
    if h[1] not in ("数学","物理","化学"):
        n+=1
        if n<=8: print("  #%s [%s/%s] %s | %s" % (h[0],h[1],h[2],h[4],h[5][:80].replace("\n"," / "),""))
print("  非数理化小计:", n)
print("\n化学样例(前6):")
m=0
for h in hit:
    if h[1]=="化学":
        m+=1
        if m<=6: print("  #%s [%s] %s | %s" % (h[0],h[2],h[4],h[5][:90].replace("\n"," / ")))
print("  化学小计:", m)
