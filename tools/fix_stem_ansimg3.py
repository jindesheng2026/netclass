import sqlite3,json,re,csv,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
I=re.compile(r'【IMG:([^】]+)】')
h=json.load(open(r"E:\jin\netclass\data\export\_red3.json",encoding="utf8"))
out=[];n=0
for qid,rid,fn,w,hh,rr,dd in h:
    s,=c.execute("select stem from questions where id=?",(qid,)).fetchone()
    ms=list(I.finditer(s or ''))
    if not ms or ms[-1].group(1)!=fn: continue
    if s[ms[-1].end():].strip(): continue
    new=s[:ms[-1].start()].rstrip()
    if len(new)<15: continue
    c.execute("update questions set stem=? where id=?",(new,qid))
    out.append([qid,rid,fn,f"{w}x{hh}",rr,dd,"红字答案图"])
    n+=1
c.commit(); print("第三批剥离",n,"题")
with open(r"E:\jin\netclass\data\export\题干带答案图_20261205.csv","a",newline="",encoding="utf-8-sig") as f:
    csv.writer(f).writerows(out)
print("池内:",c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("剩存 题干末挂图+无如图:",c.execute("select count(*) from questions where pickable=1 and stem like '%【IMG:%'").fetchone()[0])
