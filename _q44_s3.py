# -*- coding: utf-8 -*-
import csv, re, collections, json, os, sys
sys.path.insert(0, r"E:\jin\netclass")
import db

P = r"E:\jin\netclass\data\export\选项图堆题干_候选_20261214.csv"
rows = list(csv.reader(open(P, encoding="utf-8-sig")))
hdr, data = rows[0], rows[1:]
cnt = collections.Counter(r[4] for r in data)
print("图数分布:", dict(sorted(cnt.items(), key=lambda kv: int(kv[0]))))

XRE = re.compile(r"【IMG:([^】]+)】")
XY = re.compile(r"_x\d+_\d+_(\d+)\.png$")

with4 = [r for r in data if r[4] == "4"]
print("\n图数=4:", len(with4))

ok, bad = [], []
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for r in with4:
        qid, rid = int(r[0]), int(r[1])
        imgs = XRE.findall(r[5])
        if len(imgs) != 4:
            bad.append((qid, "题干图数not4", len(imgs)))
            continue
        coords = []
        for fn in imgs:
            m = XY.search(fn)
            coords.append(int(m.group(1)) if m else None)
        if None in coords:
            bad.append((qid, "no-x-in-name", imgs))
            continue
        miss = [fn for fn in imgs if not os.path.exists(os.path.join(r"E:\jin\netclass\data\media", str(rid), fn))]
        row = c.execute("select options, images, answer from questions where id=?", (qid,)).fetchone()
        ok.append(dict(qid=qid, rid=rid, imgs=imgs, coords=coords, miss=miss,
                       options=(row[0] if row else ""), images=(row[1] if row else ""),
                       answer=(row[2] if row else "")))

print("可自动化(4图+文件名带x坐标):", len(ok))
print("不可自动化:", len(bad))
for b in bad[:12]:
    print("  #%s %s %s" % b)

n_miss = sum(1 for x in ok if x["miss"])
print("\n其中磁盘缺图的:", n_miss)
json.dump(ok, open(r"E:\jin\netclass\data\export\_q44_ok.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in ok[:8]:
    print("#%-8s rid=%-7s x=%s miss=%s" % (x["qid"], x["rid"], x["coords"], x["miss"]))
    print("     opt=%s" % (x["options"] or "")[:100])
