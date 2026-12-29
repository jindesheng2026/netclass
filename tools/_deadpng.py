import sqlite3,re,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
I=re.compile(r'【IMG:([^】]*\.(?:png|wmf))】')
# 池内：现在引用 png，检查 png 是否真存在
rows=c.execute("select resource_id,stem,options,answer,analysis from questions where pickable=1").fetchall()
print("池内题",len(rows))
tot=0; miss=0; missf=set()
for rid,s,o,a,an in rows:
    for f in (s,o,a,an):
        for fn in I.findall(f or ''):
            if not fn.endswith(".png"): continue
            tot+=1
            p=os.path.join(r"E:\jin\netclass\data\media",str(rid),fn)
            if not os.path.exists(p):
                miss+=1; missf.add((rid,fn))
print("池内 png 引用",tot,"死链",miss,"涉及文件",len(missf))
for rid,fn in list(missf)[:5]: print("  ",rid,fn)
