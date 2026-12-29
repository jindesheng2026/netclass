# -*- coding: utf-8 -*-
import csv, sqlite3, os, json, re, statistics
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
rows=[r for r in csv.DictReader(open(os.path.join(OUT,"_p07_回源台账_20261216.csv"),encoding="utf-8-sig")) if r["档位"]=="A_优先核对"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

def assess(o):
    if not isinstance(o,list) or len(o)!=4: return "非四选项",[]
    lens=[len(str(x).strip()) for x in o]
    med=statistics.median(lens)
    flags=[]
    for i,x in enumerate(o):
        s=str(x).strip()
        if len(s)<=1: flags.append(f"[{i}]过短")
        # 末项/各项尾部孤立数字堆（下标、分母散落）
        tail=re.findall(r"(?:\s\d){2,}$",s)
        if tail: flags.append(f"[{i}]尾堆数字")
        # 末项明显偏长=混入散落
        if lens[i]>med*1.8 and med>=3: flags.append(f"[{i}]末项偏长{lens[i]}/{med}")
        # 纯符号无变量/汉字结构
        if re.fullmatch(r"[=+\-−/<>≤≥（）()\s.·×÷0-9]+",s): flags.append(f"[{i}]纯符号")
    return ("健全" if not flags else "散落"), flags

res=[]; grade={}
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,options,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
    try: o=json.loads(q["options"] or "[]")
    except: o=[]
    g,flags=assess(o)
    grade[g]=grade.get(g,0)+1
    res.append((q["id"],q["resource_id"],q["seq"],g,";".join(flags),q["answer"]))
print("严格分级:",grade)
clean=[x for x in res if x[3]=="健全"]
print("健全可核回池:",len(clean))
for x in clean[:40]: print(" ",x[0],x[5])
p=os.path.join(OUT,"_r95_A档严格分级_20261216.csv")
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","grade","flags","answer"]); w.writerows(res)
print("台账:",p)
con.close()
