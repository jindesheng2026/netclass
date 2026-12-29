import sqlite3, re, sys, importlib.util
spec=importlib.util.spec_from_file_location('cs',r'E:\jin\netclass\tools\calc_slicer.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
bad=0; tot=0; ex=[]
for qid,stem,ans in cur.execute("""select q.id,q.stem,q.answer from questions q join resources r on r.id=q.resource_id
 where r.is_calc=1 and q.qtype='solve' and q.stem like '计算：%' and length(q.stem)<60"""):
    expr=stem[3:].rstrip('＝=').strip()
    v=m.compute(expr)
    if v is None: continue
    tot+=1
    s=str(v)
    if ans.strip()!=s:
        bad+=1
        if len(ex)<8: ex.append((qid,stem,ans,s))
print('校验题数',tot,'答案不一致',bad)
for e in ex: print(e)
print('池:')
for r in cur.execute("select count(*),sum(has_answer) from questions where pickable=1"): print(r)
