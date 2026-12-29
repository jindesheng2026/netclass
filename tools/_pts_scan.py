import os, sys, re, json, sqlite3, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, resource_id, analysis, points FROM questions WHERE analysis IS NOT NULL AND analysis LIKE '%考点%'").fetchall()
print("解析含「考点」的题:", len(rows))
PAT = re.compile(r"[【\[]\s*考点(?:定位)?\s*[】\]]|考点\s*[:：]")
n = 0
samp = []
for q in rows:
    a = q["analysis"] or ""
    m = PAT.search(a)
    if m:
        n += 1
        if len(samp) < 6:
            samp.append((q["id"], a[m.start():m.start()+70].replace("\n"," / "), q["points"]))
print("带考点标记:", n)
for x in samp:
    print("  #%s  %s   points=%s" % x)
print()
# 形态细分
import collections
cnt = collections.Counter()
for q in rows:
    a = q["analysis"] or ""
    for m in PAT.finditer(a):
        key = a[m.start():m.start()+6]
        cnt[re.sub(r"\s+","",key)] += 1
print("标记形态 Top:", cnt.most_common(10))
c.close()
