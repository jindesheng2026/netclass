# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.options, r.ext
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.parse_status in ('parsed','noanswer')""").fetchall()
print("扫描", len(rows), flush=True)
A = re.compile(r"-\s*[，,、。）)]")            # 负号后紧跟标点
B = re.compile(r"-\s+\d")                      # 负号 + 空格 + 数字
C = re.compile(r"(?<![\d.])[34]\s+\d{1,4}(?![\d.])")   # 孤立 3/4 + 数字
hit = collections.defaultdict(list)
ext = collections.Counter()
for qid, rid, seq, st, op, e in rows:
    s = st or ""
    blob = s + "\n" + (op or "")
    tags = []
    if A.search(blob): tags.append("A负号接标点")
    if B.search(blob): tags.append("B负号接空格数字")
    if C.search(blob): tags.append("C孤立34+数字")
    if tags:
        key = "+".join(tags)
        hit[key].append((qid, rid, seq, s[:60].replace("\n", " "), e))
        ext[e] += 1
tot = sum(len(v) for v in hit.values())
print("命中", tot, "题，卷", len(set(x[1] for v in hit.values() for x in v)), flush=True)
print("按类型:", {k: len(v) for k, v in hit.items()}, flush=True)
print("按文件类型:", dict(ext), flush=True)
for k, v in hit.items():
    print("\n[%s] %d 题" % (k, len(v)))
    for x in v[:4]: print("   qid%s rid%s %s" % (x[0], x[1], repr(x[3])))
