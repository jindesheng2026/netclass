# -*- coding: utf-8 -*-
# D520-C 落库：23 坏答案+解析空壳 sev1 出池；128 解析骨架但答案在 sev2 留档
import sqlite3, os, sys, re, csv, datetime, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER,rid INTEGER,stem TEXT,answer TEXT,analysis TEXT,flag TEXT,ts TEXT)""")
IMG=qa.IMG_RE; HAN=re.compile(r'[一-鿿]+')
METHOD=re.compile(r'证明|求解|计算|化简|根据|如图可得|由.{0,6}可知|代入|解得|原式|性质|定理|定义|公式|讨论|分析|判断|比较|利用|结合|可得|求出|展开|合并|因式分解|配方|平移|对称|相似|全等')
def residue(b):
    b=IMG.sub("",b); return re.sub(r'[一-鿿\s，。；：、（）()【】．.·,;:!?！？△∠°°]','',b)
def ans_kind(a):
    a=(a or "").strip()
    if not a: return "空"
    if "【IMG:" in IMG.sub("",a): return "断头IMG"
    if IMG.search(a): return "闭合图"
    if re.search(r'学而思|培优|Zxxk|学科网|21cnj|暂无',a): return "水印/占位"
    if re.fullmatch(r'[A-D]{1,4}',a): return "正常字母"
    if len(a)<=2 and not re.search(r'[一-鿿]',a): return "短残片"
    return "正常"
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
bad=[]; hold=[]; bak=[]
for r in rows:
    an=r["analysis"] or ""; body=IMG.sub("",an).strip()
    if len(body)<6: continue
    lines=[x.strip() for x in an.split("\n") if x.strip()]
    if len(lines)<3: continue
    L=sum(len(IMG.sub("",x).strip()) for x in lines); avg=L/len(lines)
    short=sum(1 for x in lines if len(IMG.sub("",x).strip())<=3); sr=short/len(lines)
    if not (avg<=5 and sr>=0.5): continue
    nimg=len(IMG.findall(an)); han="".join(HAN.findall(body))
    if len(han)>6 or METHOD.search(body) or nimg>1 or len(residue(an))>=6: continue
    k=ans_kind(r["answer"])
    if k in ("空","断头IMG","水印/占位","短残片"):
        bad.append({"qid":r["id"],"rid":r["resource_id"],"flag":"analysis_shell","sev":1,
                    "detail":"解析空骨架且答案%s（题干符号层丢失/占位错位）"%k})
        bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"analysis_shell",datetime.datetime.now().isoformat(timespec="seconds")))
    else:
        hold.append({"qid":r["id"],"rid":r["resource_id"],"flag":"analysis_shell","sev":2,
                     "detail":"解析空骨架，答案为闭合图/正常答案，缺解析待回源"})
print("出池:",len(bad)," 留档:",len(hold))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
n1=qa.save(con,bad,source="d520c_shell")
n2=qa.save(con,hold,source="d520c_shell_hold")
con.commit()
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
fl=con.execute("SELECT sev,COUNT(*) c FROM quality_flags WHERE flag='analysis_shell' AND active=1 GROUP BY sev").fetchall()
print("写入出池:",n1," 留档:",n2," 总:",tot," 在池:",inb," flag:",[(x["sev"],x["c"]) for x in fl])
with open(os.path.join(ROOT,"data","export","d520c_bad.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","detail"])
    w.writerows([(x["qid"],x["rid"],x["detail"]) for x in bad])
con.close()
