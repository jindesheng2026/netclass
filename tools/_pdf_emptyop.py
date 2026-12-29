import sqlite3, re, sys, csv, json
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
P1=re.compile(r'[+\-×÷]\s*[=＝]')            # 运算符贴等号（左操作数丢）
P2=re.compile(r'√\s*(?:[）)，,。;；]|$)')       # 根号后无被开方数
P3=re.compile(r'[+×÷]\s*[+\-×÷]|[+\-]\s*[×÷]') # 两运算符相接
P4=re.compile(r'[\dA-Za-z）)] {2,}[=＝+\-×÷]')  # 操作数与运算符间大段空白
def hit(s):
    s=s or ""
    rs=[]
    if P1.search(s): rs.append("运算符贴等号")
    if P2.search(s): rs.append("根号空")
    if P3.search(s): rs.append("运算符相接")
    if P4.search(s): rs.append("大空白")
    return rs
rows=con.execute("""select q.id,q.resource_id,q.qtype,q.stem,q.options,r.subject,r.ext,r.name
  from questions q join resources r on q.resource_id=r.id
  where r.subject in ('数学','物理','化学') and q.pickable=1""").fetchall()
print("扫描可组卷数理化:", len(rows))
from collections import Counter
cnt_pdf=Counter(); cnt_doc=Counter(); hit_ids=Counter()
samples=[]
out=[]
for r in rows:
    txt=(r["stem"] or "")+" "+" ".join(json.loads(r["options"] or "[]"))
    rs=hit(txt)
    if not rs: continue
    key="pdf" if r["ext"]==".pdf" else "doc"
    for x in rs: (cnt_pdf if key=="pdf" else cnt_doc)[x]+=1
    if key=="pdf":
        hit_ids[r["id"]]=1
        out.append([r["id"],r["resource_id"],r["subject"],r["ext"],"/".join(rs),(r["stem"] or "")[:160]])
        if len(samples)<18 and ("运算符贴等号" in rs or "根号空" in rs):
            samples.append((r["id"], r["subject"], "/".join(rs), (r["stem"] or "")[:110]))
print("\nPDF 卷命中(可组卷):", sum(hit_ids.values()), " 按判据:", dict(cnt_pdf))
print("非 PDF 卷命中(仅参照):", sum(cnt_doc.values()), " 按判据:", dict(cnt_doc))
with open(r"E:\jin\netclass\data\export\_pdf_emptyop_20261206.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题号","卷号","学科","来源","判据","题干前160字"]); w.writerows(out)
print("\n样例:")
for s in samples: print("  #%s [%s] %s | %s" % s)
