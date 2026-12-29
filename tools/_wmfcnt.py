import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
W=re.compile(r'【IMG:([^】]*\.wmf)】')
n_stem=n_opt=n_any=0; files=set(); ids=[]
for qid,rid,stem,opts in c.execute("select id,resource_id,stem,options from questions where pickable=1"):
    s=stem or ''; o=opts or ''
    a=W.findall(s); b=W.findall(o)
    if a: n_stem+=1
    if b: n_opt+=1
    if a or b:
        n_any+=1; ids.append(qid)
        for fn in a+b: files.add((rid,fn))
print("池内题干含wmf:",n_stem,"  选项含wmf:",n_opt,"  任一:",n_any)
print("涉及 wmf 文件（去重）:",len(files))
