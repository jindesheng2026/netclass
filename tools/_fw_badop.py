import sqlite3, re, sys, json, csv, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
# 全角运算符缺项：运算符前是空白/标点（说明左操作数丢了）
FW=re.compile(r'(?:^|[\s，。；：、（(）)])[＋－×÷]\s*(?:[＝=]|$)|[＋－×÷]\s*[＝=]')
BAD_OPT=re.compile(r'^[\s＋－×÷＝=]+$')
BLANK=re.compile(r'填|□|＿|_{2,}|[（(]\s*[）)]|画√|打√|画○|打○')
rows=con.execute("""select q.id,q.qtype,q.stem,q.options,r.subject,r.ext
  from questions q join resources r on q.resource_id=r.id
  where r.subject in ('数学','物理') and q.pickable=1""").fetchall()
hit=[]; 
for r in rows:
    st=r["stem"] or ""; ops=json.loads(r["options"] or "[]"); ot=" ".join(ops)
    if BLANK.search(st) or BLANK.search(ot): continue
    why=[]
    if FW.search(st): why.append("题干全角缺项")
    if any(BAD_OPT.match(o) and len(o.strip())<=8 for o in ops): why.append("选项只剩运算符")
    if not why: continue
    hit.append([r["id"],r["qtype"],r["subject"],r["ext"],"/".join(why),st[:150]," | ".join(ops)[:120]])
print("命中共:", len(hit))
from collections import Counter
print(Counter((h[3],h[1]) for h in hit))
with open(r"E:\jin\etclass\data\export\_fw_badop_20261206.csv".replace("\\etclass","\\netclass"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题号","题型","学科","来源","判据","题干","选项"]); w.writerows(hit)
print("\n--- 前 18 条 ---")
for h in hit[:18]:
    print("#%s [%s/%s/%s] %s" % (h[0],h[1],h[2],h[4],h[5][:120].replace("\n"," / ")))
    if h[6]: print("    选项:", h[6][:110])
print("\n--- 随机 8 条 ---")
for h in random.sample(hit,min(8,len(hit))):
    print("#%s [%s/%s/%s] %s | 选项:%s" % (h[0],h[1],h[2],h[4],h[5][:100].replace("\n"," / "),h[6][:80]))
