# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=[]; n=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,q.answer,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
  WHERE q.stem IS NOT NULL"""):
    n+=1
    s=r['stem'] or ""
    if "参考数据" not in s or "≈" not in s: continue
    has_rad="√" in s or "sqrt" in s
    # 参考数据段裸数字≈小数（无根号）
    seg=s[s.find("参考数据"):]
    naked=re.findall(r"(?<![√(])(\d+(?:\.\d+)?)\s*≈\s*\d+\.\d+", seg)
    if not has_rad and naked:
        inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
        rows.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
          "学科":(r['subject'] or "").strip(),"在池":int(inpool),
          "裸数字":",".join(naked[:5]),
          "参考段":seg[:70].replace("\n"," "),"卷名":(r['name'] or "")[:36]})
print("扫描",n,"命中",len(rows),"在池",sum(x['在池'] for x in rows))
print("学科",dict(collections.Counter(x['学科'] for x in rows)))
with open(r"data\export\参考数据根式丢失候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c.close()
