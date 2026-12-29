import sqlite3, re, sys, csv, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
CJK=r'\u4e00-\u9fa5'
EQ=re.compile(r'[%s]\s*[＝=]\s*(?=[%s，。；：、）)]|$)|[＝=]\s*[%s]' % (CJK,CJK,CJK))
rows=con.execute("""select q.id,q.resource_id,q.stem,r.subject from questions q
 join resources r on q.resource_id=r.id where r.ext='.pdf' and r.subject in ('数学','物理')""").fetchall()
from collections import defaultdict
agg=defaultdict(lambda:[0,0]); hits=[]
for r in rows:
    st=r["stem"] or ""
    agg[r["resource_id"]][0]+=1
    if EQ.search(st):
        agg[r["resource_id"]][1]+=1; hits.append((r["id"],r["resource_id"],r["subject"],st))
print("PDF(数/物)题:", len(rows), "命中:", len(hits))
out=[(rid,t,b,b/t) for rid,(t,b) in agg.items() if t>=3]
out.sort(key=lambda x:-x[3])
print("有命中卷:", sum(1 for o in out if o[2]>0))
for t in (0.3,0.5,0.7):
    s=[o for o in out if o[3]>=t]; print("  ≥%.0f%%: %d 卷 / %d 题" % (t*100,len(s),sum(o[1] for o in s)))
print("737012:", [o for o in out if o[0]==737012])
with open(r"E:\jin\netclass\data\export\PDF卷残缺率3_20261206.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["卷号","题数","疑残","残缺率"]); [w.writerow(o) for o in out]
print("\n随机 12 题：")
for h in random.sample(hits,12): print("  #%s 卷%s [%s] %s" % (h[0],h[1],h[2],h[3][:110].replace("\n"," / ")))
