import sys, re, json, collections; sys.path.insert(0,r"E:\jin\netclass")
import db
CIR=set("①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮")
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    rows=conn.execute("select id,qtype,answer,options from questions where pickable=1 and answer is not null and length(answer)<=4").fetchall()
bad=[];c=collections.Counter()
for r in rows:
    a=(r[2] or "").replace(" ","").replace("\u3000","")
    if not a: continue
    if any(ch in CIR for ch in a): continue   # ①②④ 是有效多选答案
    if a in ("×","√","✓","✔","对","错","正确","错误"): continue  # 判断题
    if not re.search(r"[0-9A-Za-z\u4e00-\u9fa5]", a):
        bad.append(r); c[a]+=1
print("答案仅剩符号:",len(bad))
print("TOP:",c.most_common(12))
by=collections.Counter(r[1] for r in bad)
print("题型分布:",by.most_common())
json.dump([r[0] for r in bad],open(r"E:\jin\netclass\data\export\答案为标点_20261214.json","w"),ensure_ascii=False)
print("已存清单")
