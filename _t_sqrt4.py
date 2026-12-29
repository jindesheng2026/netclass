import sqlite3, re, random
DB=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(DB,timeout=180)
rows=c.execute("""
 select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.images,r.name
 from questions q join resources r on r.id=q.resource_id
 where r.subject='数学' and q.pickable=1 and instr(q.stem,'√')=0
   and (instr(q.stem,'在实数范围内有意义')>0 or instr(q.stem,'实数范围内有意义')>0
        or instr(q.stem,'二次根式')>0 or instr(q.stem,'根号')>0)
""").fetchall()
def cn(s): return len(re.sub(r"[^\u4e00-\u9fa5]","",s or ""))
EX1=re.compile(r"^\W*\d+\s*的\s*(算术平方根|平方根|立方根|n次方根)")
EX2=re.compile(r"被开方数|小数点|【知识点】|【考点】|了解|掌握|理解|课程标准")
strict=[]
for qid,rid,seq,qt,stem,opt,imgs,vol in rows:
    o=opt or ""; im=imgs or ""
    if "√" in o or "IMG" in o: continue
    if im not in ("","[]"): continue
    if cn(stem)>50: continue
    if EX1.search(stem.strip()): continue
    if EX2.search(stem): continue
    if "保留根号" in stem or "最简二次根式" in stem or "同类二次根式" in stem: continue
    if "下列各式" in stem and "有意义" not in stem: continue
    strict.append((qid,rid,seq,qt,stem,vol))
print("保守档:",len(strict),"卷:",len({x[1] for x in strict}))
import collections; print(collections.Counter(x[3] for x in strict))
random.seed(23)
for x in random.sample(strict,min(26,len(strict))):
    print(x[0],x[1],"|",x[4].replace("\n"," ")[:86])
