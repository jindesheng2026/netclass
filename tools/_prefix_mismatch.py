# -*- coding: utf-8 -*-
import sqlite3, json, re, collections, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
pat = re.compile(r"^(?:p|g|fix_)?(\d{1,7})[_\.]")
mismatch_q = collections.Counter(); mismatch_img = 0; total_img = 0; total_q = 0
sample = []
for qid, rid, imgs in c.execute("select id, resource_id, images from questions where pickable=1 and images is not null and images!='[]'"):
    try: arr = json.loads(imgs)
    except: continue
    if not arr: continue
    total_q += 1
    bad = []
    for fn in arr:
        total_img += 1
        m = pat.match(fn)
        if m and str(m.group(1)) != str(rid):
            bad.append(fn)
    if bad:
        mismatch_img += len(bad)
        mismatch_q[rid] += 1
        if len(sample) < 12: sample.append((qid, rid, bad[:3]))
print("池内带图题 %d / 图 %d" % (total_q, total_img))
print("前缀与卷id不符: 图 %d 张, 题 %d 条, 涉及卷 %d" % (mismatch_img, sum(mismatch_q.values()), len(mismatch_q)))
print("TOP 卷:", mismatch_q.most_common(15))
for s in sample: print(s)
# 抽样验证：不符的图在“前缀目录”里是否真存在
ok = 0; n = 0
for rid, cnt in list(mismatch_q.items())[:200]:
    for (imgs,) in c.execute("select images from questions where resource_id=? and pickable=1 and images is not null and images!='[]'", (rid,)):
        arr = json.loads(imgs) if imgs else []
        for fn in arr:
            m = pat.match(fn)
            if m and str(m.group(1)) != str(rid):
                n += 1
                alt = r"E:\jin\netclass\data\media\%s\%s" % (m.group(1), fn)
                if os.path.exists(alt) and os.path.getsize(alt) > 0: ok += 1
print("抽样 %d 张，在前缀目录中真实存在且非空: %d (%.1f%%)" % (n, ok, 100.0*ok/max(n,1)))
