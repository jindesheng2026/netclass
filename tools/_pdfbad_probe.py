import sqlite3, re, csv, sys, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
print("PDF 卷:", con.execute("select count(*) from resources where lower(ext)='pdf'").fetchone()[0])
rows=con.execute("""select q.id,q.stem,q.options,r.id rid,r.path,r.subject from questions q join resources r
  on q.resource_id=r.id where lower(r.ext)='pdf' and r.subject in ('数学','物理','化学') and q.pickable=1""").fetchall()
print("PDF 来源可组卷题:", len(rows))
C={
 "C1 运算符后接等号": re.compile(r'[+\-×÷]\s*[=＝]'),
 "C2 等号后接运算符再断句": re.compile(r'[=＝]\s*[+\-×÷]\s*(?:[，。；,;）)]|$)'),
 "C3 等号后直接断句/结尾": re.compile(r'[=＝]\s*(?:[，。；,;）)]|$)'),
 "C4 孤立运算符": re.compile(r'(?:^|[\s（(，,；;])[+\-×÷](?:[，。；,;）)]|$)'),
 "C5 字母数字间裸空格": re.compile(r'[0-9A-Za-z)）]\s+[0-9A-Za-z(（]'),
}
hits={k:[] for k in C}
for r in rows:
    st=(r["stem"] or "")+" "+" ".join(__import__("json").loads(r["options"] or "[]"))
    for k,p in C.items():
        m=p.search(st)
        if m: hits[k].append((r["id"],r["rid"],r["subject"],m.group(0),r["stem"]))
for k in C: print(k, len(hits[k]))
random.seed(7)
for k in C:
    print("\n===== "+k+f" 样本 {min(12,len(hits[k]))} 条 =====")
    for h in random.sample(hits[k], min(12,len(hits[k]))):
        print(f'  #{h[0]} [{h[2]}] 命中「{h[3]}」| {h[4][:90]}')
# 交集/并集
ids={k:set(h[0] for h in v) for k,v in hits.items()}
u=set().union(*ids.values()); print("\n并集:", len(u), " 同时命中>=2:", sum(1 for i in u if sum(i in s for s in ids.values())>=2))
