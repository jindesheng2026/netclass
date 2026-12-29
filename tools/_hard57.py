# -*- coding: utf-8 -*-
import csv, json, sqlite3, collections
p = r"E:\jin\netclass\data\export\图片体检_全量_20261205.csv"
with open(p, encoding="utf-8-sig") as f:
    rd = csv.reader(f); head = next(rd); rows = list(rd)
print("列:", head)
i_type = head.index("问题"); i_rid = head.index("卷id"); i_fn = head.index("题图")
hard = [r for r in rows if r[i_type] in ("0字节","文件缺失","无法打开")]
print("硬错误", len(hard))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
out = []
for r in hard:
    rid, fn = r[i_rid], r[i_fn]
    qs = c.execute("select id,seq,qtype,substr(stem,1,120),images,pickable,has_answer from questions where resource_id=? and images like ?", (rid, "%"+fn+"%")).fetchall()
    for q in qs:
        imgs = json.loads(q[4]) if q[4] else []
        out.append([q[0], rid, q[1], q[2], r[i_type], fn, len(imgs), "唯一图" if len(imgs)==1 else "多图(%d)"%len(imgs), q[6], q[5], (q[3] or "").replace("\n"," ")])
print("命中题数", len(out), "去重题", len(set(o[0] for o in out)))
print("唯一图题", sum(1 for o in out if o[7]=="唯一图"))
print("题型分布", collections.Counter(o[3] for o in out))
print("pickable 分布", collections.Counter(o[9] for o in out))
print("--- 明细 ---")
for o in out[:60]: print(o[0], "rid",o[1],"seq",o[2],o[3],o[4],o[7],"pick",o[9],"答",o[8],"|",o[10][:70])
import io
op = r"E:\jin\netclass\data\export\硬错误图_57张清单_20261205.csv"
with open(op,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","题型","问题","文件名","本题图数","图情况","has_answer","pickable","题干开头"])
    w.writerows(out)
print("写出", op, len(out))
