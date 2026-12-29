# -*- coding: utf-8 -*-
import sqlite3, json, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
pat = re.compile(r"^(?:p|g|fix_)?(\d{1,7})[_\.]")
pairs = collections.Counter()
for rid, imgs in c.execute("select resource_id, images from questions where pickable=1 and images is not null and images!='[]'"):
    try: arr = json.loads(imgs)
    except: continue
    for fn in arr or []:
        m = pat.match(fn)
        if m and str(m.group(1)) != str(rid):
            pairs[(rid, m.group(1))] += 1
print("卷对 %d" % len(pairs))
same = 0; diff = []
for (a,b), n in pairs.most_common(30):
    ra = c.execute("select name,ext,subject from resources where id=?", (a,)).fetchone()
    rb = c.execute("select name,ext,subject from resources where id=?", (b,)).fetchone()
    na = ra[0] if ra else "?"; nb = rb[0] if rb else "?"
    core_a = re.sub(r"\.(pdf|docx|doc)$","",na or "")
    core_b = re.sub(r"\.(pdf|docx|doc)$","",nb or "")
    flag = "同名" if core_a == core_b else "不同"
    if core_a == core_b: same += 1
    else: diff.append((a,b,na,nb))
    print("%-6s(%-4s)->%-6s(%-4s) %s %s | %s || %s" % (a, ra[1] if ra else "?", b, rb[1] if rb else "?", n, flag, (na or "")[:28], (nb or "")[:28]))
print("\n前30对中同名 %d / 不同 %d" % (same, len(diff)))
