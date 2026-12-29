import sqlite3,re,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
W=re.compile(r'【IMG:([^】]*\.wmf)】')
rows=c.execute("select resource_id,stem,options,answer,analysis from questions where stem like '%.wmf】%' or options like '%.wmf】%' or answer like '%.wmf】%' or analysis like '%.wmf】%'").fetchall()
print("剩余题",len(rows))
files=set()
for rid,s,o,a,an in rows:
    for f in (s,o,a,an):
        for fn in W.findall(f or ''): files.add((rid,fn))
print("去重文件",len(files))
have=miss=0; misslist=[]
for rid,fn in files:
    p=os.path.join(r"E:\jin\netclass\data\media",str(rid),fn[:-4]+".png")
    if os.path.exists(p): have+=1
    else: miss+=1; misslist.append(os.path.join(r"E:\jin\netclass\data\media",str(rid),fn))
print("已有png",have,"缺",miss)
open(r"E:\jin\netclass\data\export\_wmf_list2.txt","w",encoding="utf-8").write("\n".join(misslist))
print("待转列表已写",len(misslist))
