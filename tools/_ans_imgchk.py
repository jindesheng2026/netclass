# -*- coding: utf-8 -*-
"""全库答案图体检：答案里的 【IMG:】 有多少在自己卷目录找不到、有多少标记没闭合"""
import os, re, sqlite3, collections, json
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
c = sqlite3.connect(r"data/app.db")
st = collections.Counter()
rows = c.execute("SELECT id, resource_id, answer FROM questions "
                 "WHERE answer LIKE '%【IMG%'").fetchall()
print("带图答案", len(rows), flush=True)
cache = {}
samples = []
for qid, rid, ans in rows:
    st["答案"] += 1
    if ans.count("【IMG") != len(IMG.findall(ans)):
        st["标记未闭合"] += 1
        if len(samples) < 10:
            samples.append([qid, rid, "未闭合", ans[-40:]])
    d = os.path.join("data/media", str(rid))
    miss = 0
    for fn in IMG.findall(ans):
        root = os.path.splitext(fn)[0]
        key = (rid, root)
        ok = cache.get(key)
        if ok is None:
            ok = any(os.path.exists(os.path.join(d, root + e)) for e in ALT)
            cache[key] = ok
        if not ok:
            miss += 1
    if miss:
        st["题带缺图"] += 1
        st["缺图张数"] += miss
        if len(samples) < 20 and len(samples) < 10 and miss:
            samples.append([qid, rid, "缺图%d" % miss, ans[:50]])
print(dict(st))
json.dump({"stat": st, "samples": samples}, open(r"data\_ans_imgchk.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
