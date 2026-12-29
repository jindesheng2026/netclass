# -*- coding: utf-8 -*-
import sqlite3, re, sys, json, csv
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
FW=re.compile(r'(?:^|[\s，。；：、（(）)])[＋－×÷]\s*(?:[＝=]|$)|[＋－×÷]\s*[＝=]')
EQ=re.compile(r'(?:^|[\s，。；：、（(【])[＝=]\s*(?=[，。；：、）)】]|$)')
EMPTY_PAREN=re.compile(r'[（(]\s*[）)]|＿|_{3,}')
TOK=re.compile(r'\S+')
def frag(st):
    ts=TOK.findall(st or "")
    if len(ts)<8: return False
    short=sum(1 for t in ts if len(t)<=1 and (t.isdigit() or t.isalpha()))
    return short/len(ts) >= 0.30
def badq(st):
    reasons=[]
    if FW.search(st): reasons.append("全角缺项")
    if EQ.search(st): reasons.append("孤立等号")
    if EMPTY_PAREN.search(st): reasons.append("空括号")
    if frag(st): reasons.append("碎片化")
    return reasons
rows=con.execute("""select q.id,q.resource_id,q.stem,r.subject,r.question_count from questions q
 join resources r on q.resource_id=r.id where r.ext='.pdf' and r.subject in ('数学','物理','化学')""").fetchall()
print("PDF 可组卷题:", len(rows))
from collections import defaultdict
agg=defaultdict(lambda:[0,0,None,None]); whyc=defaultdict(lambda: defaultdict(int))
for r in rows:
    st=r["stem"] or ""
    rs=badq(st)
    a=agg[r["resource_id"]]; a[0]+=1
    if rs:
        a[1]+=1
        for x in rs: whyc[r["resource_id"]][x]+=1
    a[2]=r["subject"]; a[3]=r["question_count"]
out=[]
for rid,(tot,bad,sub,qc) in agg.items():
    if tot<5: continue
    out.append((rid,sub,tot,bad,bad/tot,qc))
out.sort(key=lambda x:-x[4])
with open(r"E:\jin\netclass\data\export\PDF卷残缺率_20261206.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["卷号","学科","题数","疑似残缺","残缺率","卷原题数"]); w.writerows(out)
print("统计卷数(≥5题):", len(out))
for t in (0.3,0.5,0.7,0.9):
    sel=[o for o in out if o[4]>=t]
    print("  残缺率≥%.0f%%: %d 卷 / %d 题" % (t*100, len(sel), sum(o[2] for o in sel)))
print("\n上海卷 737012:", [o for o in out if o[0]==737012])
print("\n前 15 名:")
for o in out[:15]: print("  #%s [%s] %d 题中 %d 疑残 (%.0f%%)" % (o[0],o[1],o[2],o[3],o[4]*100))
print("\n率 0.5~0.7 的 8 个卷抽样:")
for o in [x for x in out if 0.5<=x[4]<0.7][:8]: print("  #%s [%s] %d/%d (%.0f%%)" % (o[0],o[1],o[3],o[2],o[4]*100))
