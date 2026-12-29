import sys, re, collections; sys.path.insert(0,r"E:\jin\netclass")
import db
IMG=re.compile(r"【IMG:([^】]{0,300})】")
BAD=re.compile(r"[\u4e00-\u9fff\n（）()，。；：、]")
tot=collections.Counter(); bad=collections.Counter()
COND="stem like '%【IMG:%' or options like '%【IMG:%' or answer like '%【IMG:%' or analysis like '%【IMG:%'"
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000"); cur=0
    while True:
        rows=conn.execute("select id,stem,options,answer,analysis from questions where id>? and (%s) order by id limit 5000"%COND,(cur,)).fetchall()
        if not rows: break
        for r in rows:
            cur=r[0]
            for i,c in enumerate(("stem","options","answer","analysis")):
                for m in IMG.finditer(r[i+1] or ""):
                    tot[c]+=1
                    if BAD.search(m.group(1)): bad[c]+=1
        if cur%200000<5000: print("…",cur,"断头累计",sum(bad.values()),flush=True)
print("IMG 标记",dict(tot)); print("断头(标签内混文字)",dict(bad))
