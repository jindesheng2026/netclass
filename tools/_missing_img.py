import sqlite3, os, json, sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

c = sqlite3.connect(r"data/app.db")
r = c.execute("select id,pickable,cond_reason,images from questions where id=1293185").fetchone()
print("1293185:", r[0], "pickable=", r[1], "reason=", r[2])
print("images:", r[3][:120])

b = r"data/media/27677"
print("媒体目录存在:", os.path.isdir(b), len(os.listdir(b)) if os.path.isdir(b) else 0)

# 可进卷但引用的图文件缺失/0字节
rows = c.execute("select id, resource_id, images from questions where pickable=1 and images<>'[]' and images is not null").fetchall()
print("可进卷带图题:", len(rows))
bad = 0
sample = []
for qid, rid, imgs in rows:
    try:
        arr = json.loads(imgs)
    except Exception:
        continue
    for fn in arr:
        p = os.path.join(r"data/media", str(rid), fn)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            bad += 1
            if len(sample) < 5:
                sample.append((qid, rid, fn))
            break
print("其中至少一张图缺失/0字节:", bad)
print(sample)
