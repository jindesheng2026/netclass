import sqlite3, re, sys, csv
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
CJK=r'\u4e00-\u9fa5'
EQ=re.compile(r'[%s]\s*[＝=]\s*[%s]' % (CJK,CJK))
rows=con.execute("""select q.id,q.resource_id,q.stem,r.subject from questions q
 join resources r on q.resource_id=r.id where r.ext='.pdf' and r.subject in ('数学','物理','化学')""").fetchall()
from collections import defaultdict
agg=defaultdict(lambda:[0,0]); samp=[]
for r in rows:
    st=r["stem"] or ""
    agg[r["resource_id"]][0]+=1
    if EQ.search(st):
        agg[r["resource_id"]][1]+=1
        if len(samp)<12: samp.append((r["id"],r["subject"],st))
print("PDF 题:", len(rows), " 命中题:", sum(v[1] for v in agg.values()))
out=[(rid,t,b,b/t) for rid,(t,b) in agg.items() if t>=3]
out.sort(key=lambda x:-x[3])
with open(r"E:\jin\netclass\data\export\PDF卷残缺率2_20261206.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["卷号","题数","疑残","残缺率"]); [w.writerow(o) for o in out]
print("有命中的卷:", sum(1 for o in out if o[2]>0))
for t in (0.5,0.7,0.9):
    s=[o for o in out if o[3]>=t]; print("  ≥%.0f%%: %d 卷 / %d 题" % (t*100,len(s),sum(o[1] for o in s)))
print("737012:", [o for o in out if o[0]==737012], " 850:", [o for o in out if o[0]==850])
print("\n样例:")
for s in samp: print("  #%s [%s] %s" % (s[0],s[1],s[2][:120].replace("\n"," / ")))
