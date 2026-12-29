import sqlite3,re,os
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
I=re.compile(r'【IMG:([^】]*\.png)】')
rows=c.execute("select id,resource_id,stem,options,answer,analysis from questions where pickable=1").fetchall()
def dead(rid,fn): return not os.path.exists(os.path.join(r"E:\jin\netclass\data\media",str(rid),fn))
bad_stem=set(); bad_ana=set(); bad_ans=set()
for qid,rid,s,o,a,an in rows:
    if any(dead(rid,fn) for fn in I.findall(s or '')+I.findall(o or '')): bad_stem.add(qid)
    if any(dead(rid,fn) for fn in I.findall(a or '')): bad_ans.add(qid)
    if any(dead(rid,fn) for fn in I.findall(an or '')): bad_ana.add(qid)
print("题干/选项有死链:",len(bad_stem),"题")
print("答案有死链:",len(bad_ans),"题")
print("解析有死链:",len(bad_ana),"题")
print("合计唯一:",len(bad_stem|bad_ans|bad_ana))
