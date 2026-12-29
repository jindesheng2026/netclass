import sqlite3, re, sys, csv, json
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
P1=re.compile(r'[+\-×÷]\s*[=＝]')
P2=re.compile(r'√\s*(?:[）)，,。;；]|$)')
P3=re.compile(r'[+×÷]\s*[+\-×÷]|[+\-]\s*[×÷]')
BLANK=re.compile(r'填|□|＿|＿＿|_ {2,}|[（(]\s*[）)]|画√|打√')
rows=con.execute("""select q.id,q.qtype,q.stem,q.options,r.subject,r.ext
  from questions q join resources r on q.resource_id=r.id
  where r.subject in ('数学','物理','化学') and q.pickable=1""").fetchall()
from collections import Counter
c=Counter(); out=[]; samples=[]
for r in rows:
    st=r["stem"] or ""; opts=" ".join(json.loads(r["options"] or "[]"))
    if BLANK.search(st) or BLANK.search(opts): continue
    txt=st+" "+opts; rs=[]
    if P1.search(txt): rs.append("运算符贴等号")
    if re.search(r'根号|根式', st) and P2.search(txt): rs.append("根号空")
    if P3.search(txt): rs.append("运算符相接")
    if not rs: continue
    c[(r["ext"],r["qtype"])]+=1
    out.append([r["id"],r["qtype"],r["subject"],r["ext"],"/".join(rs),st[:160]])
    if len(samples)<20: samples.append((r["id"],r["subject"],r["qtype"],"/".join(rs),st[:100]))
print("命中总数:", len(out))
for k,v in sorted(c.items(), key=lambda x:-x[1]): print("  ", k, v)
with open(r"E:\jin\netclass\data\export\_pdf_emptyop2_20261206.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题号","题型","学科","来源","判据","题干前160字"]); w.writerows(out)
print("\n样例:")
for s in samples: print("  #%s [%s/%s] %s | %s" % s)
