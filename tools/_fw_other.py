import sqlite3, re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
FW=re.compile(r'(?:^|[\s，。；：、（(）)])[＋－×÷]\s*(?:[＝=]|$)|[＋－×÷]\s*[＝=]')
BAD_OPT=re.compile(r'^[\s＋－×÷＝=]+$')
BLANK=re.compile(r'填|□|＿|_{2,}|[（(]\s*[）)]|画√|打√|画○|打○')
rows=con.execute("""select q.id,q.qtype,q.stem,q.options,r.subject,r.ext from questions q
 join resources r on q.resource_id=r.id where q.pickable=1""").fetchall()
n=0
for r in rows:
    st=r["stem"] or ""; ops=json.loads(r["options"] or "[]"); ot=" ".join(ops)
    if BLANK.search(st) or BLANK.search(ot): continue
    if r["subject"] in ("数学","物理"): continue
    why=[]
    if FW.search(st): why.append("题干全角缺项")
    if any(BAD_OPT.match(o) and len(o.strip())<=8 for o in ops): why.append("选项只剩运算符")
    if not why: continue
    n+=1
    print("#%s [%s/%s] %s" % (r["id"], r["subject"], "/".join(why), st[:110].replace("\n"," / ")))
    if ot: print("     选项:", ot[:100])
print("合计:", n)
