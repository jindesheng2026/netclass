# -*- coding: utf-8 -*-
import sqlite3, json, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
roll = set(json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"])
ok = [x for x in json.load(open(r"E:\jin\netclass\data\export\_ha_fix_20261205.json"))["ids"] if x not in roll]
ph = ",".join("?"*len(ok))
rows = c.execute("select id,qtype,answer from questions where id in (%s)" % ph, ok).fetchall()
pat = collections.Counter(); odd = []
for q,qt,an in rows:
    a=(an or "").strip()
    if re.fullmatch(r"[-+−±]?\d+(\.\d+)?\s*[．。]?", a): k="数值"
    elif re.fullmatch(r"[A-F]", a): k="单字母"
    elif re.search(r"见解析|解[:：]|证明|略", a): k="见解析/解题过程"
    elif len(a) <= 12: k="其他短串"
    else: k="长文本"
    pat[k]+=1
    if k in ("其他短串",): odd.append((q,qt,a))
print(pat)
import random; random.seed(11)
for q,qt,a in random.sample(odd, min(10,len(odd))):
    print(" [%s][%s] %r" % (q,qt,a))
