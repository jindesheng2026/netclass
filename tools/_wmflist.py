import sqlite3,re,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
W=re.compile(r'【IMG:([^】]*\.wmf)】')
files=set()
for rid,stem,opts in c.execute("select resource_id,stem,options from questions where pickable=1"):
    for fn in W.findall(stem or '')+W.findall(opts or ''):
        files.add(os.path.join(r"E:\jin\netclass\data\media",str(rid),fn))
exist=[p for p in files if os.path.exists(p)]
print("去重",len(files),"存在",len(exist),"缺",len(files)-len(exist))
open(r"E:\jin\netclass\data\export\_wmf_list.txt","w",encoding="utf-8").write("\n".join(exist))
print("列表已写")
