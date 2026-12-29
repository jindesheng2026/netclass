import sqlite3,json,re,csv,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
d=json.load(open(r"E:\jin\netclass\data\export\_redans.json",encoding="utf8"))
I=re.compile(r'【IMG:([^】]+)】')
out=[]; done=0
for qid,rid,fn,w,h,rr,dd in d:
    s,=c.execute("select stem from questions where id=?",(qid,)).fetchone()
    ms=list(I.finditer(s or ''))
    if not ms: continue
    last=ms[-1]
    if last.group(1)!=fn: continue
    if s[last.end():].strip(): continue
    new=s[:last.start()].rstrip()
    if len(new)<15: continue
    c.execute("update questions set stem=? where id=?",(new,qid))
    out.append([qid,rid,fn,f"{w}x{h}",rr,dd,s[-60:],new[-60:]])
    done+=1
c.commit()
p=r"E:\jin\netclass\data\export\题干带答案图_20261205.csv"
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    wtr=csv.writer(f); wtr.writerow(["题id","卷id","图","尺寸","红像素比","黑像素比","原题干尾","新题干尾"])
    wtr.writerows(out)
print("剥离",done,"题 ->",p)
print("池内:",c.execute("select count(*) from questions where pickable=1").fetchone()[0])
