import sqlite3, re, sys, json, csv, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
# 孤立等号：等号两侧都没有操作数
EQ=re.compile(r'(?:^|[\s，。；：、（(【])[＝=]\s*(?=[\s，。；：、）)】]|$)')
BLANK=re.compile(r'填|□|＿|_{2,}|[（(]\s*[）)]|画√|打√|画○|打○')
rows=con.execute("""select q.id,q.qtype,q.stem,q.options,r.subject,r.ext
  from questions q join resources r on q.resource_id=r.id
  where r.subject in ('数学','物理') and q.pickable=1""").fetchall()
hit=[]
for r in rows:
    st=r["stem"] or ""
    if BLANK.search(st): continue
    if EQ.search(st):
        hit.append([r["id"],r["qtype"],r["subject"],r["ext"],st[:150]])
print("孤立等号命中:", len(hit))
from collections import Counter
print(Counter((h[2],h[3],h[1]) for h in hit))
with open(r"E:\jin\netclass\data\export\_lonely_eq_20261206.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题号","题型","学科","来源","题干"]); w.writerows(hit)
fw=set(int(r["题号"]) for r in csv.DictReader(open(r"E:\jin\netclass\data\export\_fw_badop_20261206.csv",encoding="utf-8-sig")))
print("与全角缺项集交集:", len(fw & set(h[0] for h in hit)), " 合计去重:", len(fw | set(h[0] for h in hit)))
s737=set(r[0] for r in con.execute("select id from questions where resource_id=737012"))
print("上海卷 21 题中被孤立等号命中:", len(s737 & set(h[0] for h in hit)))
print("\n--- 前 15 条 ---")
for h in hit[:15]: print("#%s [%s/%s] %s" % (h[0],h[1],h[3],h[4].replace("\n"," / ")))
print("\n--- 随机 10 条 ---")
for h in random.sample(hit,min(10,len(hit))): print("#%s [%s/%s] %s" % (h[0],h[1],h[3],h[4].replace("\n"," / ")))
