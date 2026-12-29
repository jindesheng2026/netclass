import json, sqlite3, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
d = json.load(open(r"E:\jin\netclass\data\_shift2.json", encoding="utf-8"))
print("候选总数", len(d), "字段", d[0])
# 过滤：B 题 stem 是否仍有双空格、图是否仍挂在 B
left = []
for x in d:
    qid = x[0]
    r = c.execute("select stem, images, pickable from questions where id=?", (qid,)).fetchone()
    if not r:
        continue
    s, imgs, pk = r
    if "  " in (s or "") and x[4] in (imgs or ""):
        left.append(x)
print("仍满足双空格且图仍挂着的", len(left))
for x in left[:5]:
    print(" ", x[0], "A=", x[1], "seq=", x[3], "|", (x[5] or "")[-50:])
json.dump(left, open(r"E:\jin\netclass\data\_shift_left.json", "w", encoding="utf-8"), ensure_ascii=False)
