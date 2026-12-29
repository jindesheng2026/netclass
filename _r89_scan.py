# -*- coding: utf-8 -*-
import sqlite3, sys, io, re, os, csv
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()

def clean(a):
    if a is None: return ""
    return re.sub(r"[．.。　\s、,，:：;；()（）°^*]+","",str(a))

rows=cur.execute("""SELECT id,resource_id rid,seq,qtype,stem,answer,analysis,
has_answer,pickable,is_final,opts_bad FROM questions
WHERE qtype IN ('fill','solve')""").fetchall()
print("扫描题数", len(rows))

A=[]; B=[]; C=[]
for r in rows:
    stem=r["stem"] or ""; ans=r["answer"] or ""
    ac=clean(ans)
    pool = (r["pickable"]==1 and r["is_final"]==0 and (r["opts_bad"] or 0)==0)
    # A: 文字答案被填进空（答案词出现在题干尾部）
    if r["qtype"]=="fill" and ac and len(ac)<=6:
        tail=stem[-16:]
        if ac in clean(tail):
            A.append((r["id"],r["rid"],r["seq"],r["qtype"],stem[:120],ans,"在池" if pool else "池外"))
    # B: 答案图挂在题干末尾，answer 空或仅标点
    if "【IMG:" in stem and not ac:
        m=re.findall(r"【IMG:([^\】]+)】", stem)
        if m and stem.rstrip().endswith("】"):
            B.append((r["id"],r["rid"],r["seq"],r["qtype"],stem[:120],ans,",".join(m),"在池" if pool else "池外"))
    # C: 连比/分式上下两行散落：末行孤立分母短数字，上行含连续等号连比
    if "\n" in stem:
        lines=[x.strip() for x in stem.split("\n") if x.strip()]
        if len(lines)>=2:
            last=lines[-1]; up=lines[-2]
            if re.fullmatch(r"[0-9２３４５６７８９\s/]+", last) and ("=" in up or "＝" in up) and len(last)<=12:
                C.append((r["id"],r["rid"],r["seq"],r["qtype"],stem[:140],ans,"在池" if pool else "池外"))

def stat(lst):
    return len(lst), sum(1 for x in lst if x[-1]=="在池")
for name,lst in (("A 文字答案入空",A),("B 答案图入题干",B),("C 连比两行散落",C)):
    t,p=stat(lst); print(f"{name}: 总 {t} / 在池 {p}")

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
for name,lst,head in (
    ("填空答案文字入空候选_20261216.csv",A,["id","rid","seq","qtype","stem","answer","pool"]),
    ("答案图混入题干候选_20261216.csv",B,["id","rid","seq","qtype","stem","answer","imgs","pool"]),
    ("连比分式两行散落候选_20261216.csv",C,["id","rid","seq","qtype","stem","answer","pool"]),
):
    with open(rf"E:\jin\netclass\data\export\{name}","w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f); w.writerow(head); w.writerows(lst)
    print("导出", name, len(lst))
con.close()
