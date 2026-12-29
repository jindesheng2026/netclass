# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.options, q.answer, q.analysis, r.ext, r.name
                    from questions q join resources r on q.resource_id=r.id
                    where q.pickable=1 and r.parse_status in ('parsed','noanswer')
                      and (q.analysis like '%√%' or q.answer like '%√%')""").fetchall()
print("解析/答案含√的题", len(rows), flush=True)
hit = []
for qid, rid, seq, st, op, an, al, e, nm in rows:
    body = (st or "") + (op or "")
    if "√" in body: continue          # 题干已有根号，正常
    # 题干应是「减号 + 数字」但缺根号，或选项里有孤立负号
    if re.search(r"-\s*\d", body) or re.search(r"-\s*[，,、）)]", body) or re.search(r"选项?.*-\s*$", body):
        hit.append((qid, rid, seq, e, (st or "")[:70].replace("\n"," "), (al or "").replace("\n"," ")[:70], nm))
print("高置信：题干无√但解析有√", len(hit), "题，卷", len(set(h[1] for h in hit)), flush=True)
print("文件类型", collections.Counter(h[3] for h in hit), flush=True)
for h in hit[:10]:
    print("\n qid%s rid%s seq%s" % (h[0], h[1], h[2]))
    print("   题干:", repr(h[4])); print("   解析:", repr(h[5]))
p = r"E:\jin\netclass\data\export\矢量根号丢失_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["题id","卷id","seq","文件类型","题干","解析片段","卷名"]); w.writerows(hit)
print("\n->", p)
