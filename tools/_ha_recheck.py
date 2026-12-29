# -*- coding: utf-8 -*-
import sqlite3, re, json, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
ids = json.load(open(r"E:\jin\netclass\data\export\_ha_fix_20261205.json"))["ids"]
ph = ",".join("?"*len(ids))
rows = c.execute("select id,qtype,answer,analysis,options from questions where id in (%s)" % ph, ids).fetchall()
bad = collections.Counter(); badids = collections.defaultdict(list)
for qid, qt, an, ana, opt in rows:
    a = (an or "").strip()
    low = a.replace(" ", "")
    if qt in ("solve","fill") and re.fullmatch(r"[A-D]", low):
        key = "解答/填空题为单个选项字母"
    elif qt == "choice" and not re.fullmatch(r"[A-D]", low) and len(a) > 30:
        key = "选择题答案超30字(疑似解析混入)"
    elif not a:
        key = "答案空"
    else:
        continue
    bad[key] += 1; badids[key].append(qid)
print("复核", len(rows), "→ 可疑", dict(bad))
for k, v in badids.items():
    print(k, "样例", v[:5])
json.dump({k: v for k, v in badids.items()}, open(r"E:\jin\netclass\data\export\_ha_suspect.json","w"), ensure_ascii=False)
print("题型分布", collections.Counter(r[1] for r in rows))
