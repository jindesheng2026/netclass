# -*- coding: utf-8 -*-
import sys, json, re, io
sys.path.insert(0, r"E:\jin\netclass")
import db
APPLY = "--apply" in sys.argv
STEM = ("（24-25 七年级下·江苏南通·期中）如图，两个完全一样的直角三角形重叠在一起，将其中一个三角形沿着点 B "
        "到点 C 的方向平移到三角形 DEF 的位置，AB=12，DO=4，平移距离为 6，则阴影部分面积为（　）"
        "【IMG:p743351_x11_4_54.png】")
old = db.q1("select stem from questions where id=?", (2148862,))["stem"]
print("修前尾:", old[-60:])
print("修后尾:", STEM[-60:])
print("修前 IMG 数:", old.count("【IMG:"), "→ 修后:", STEM.count("【IMG:"))
if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _q2148862_bak")
        conn.execute("create table _q2148862_bak as select id,stem from questions where id=2148862")
        conn.execute("UPDATE questions SET stem=? WHERE id=?", (STEM, 2148862)); conn.commit()
        r = conn.execute("select stem from questions where id=2148862").fetchone()[0]
        print("已写库；页脚残留:", "学生版" in r, " IMG:", r.count("【IMG:"))
else:
    print("dry")
# ---- 全库：stem 尾部混入页眉/页脚 ----
PAT = re.compile(r"(（学生版）|（解析版）|学生版）|解析版）|（解析）|微信公众号|资料库|第\s*\d+\s*页)")
rows = db.qall("select id,resource_id,stem from questions where pickable=1")
hit=[]; rids=set()
for r in rows:
    t=(r["stem"] or "").strip()
    if len(t)<10: continue
    tail=t[-52:]
    m=PAT.search(tail)
    if m:
        hit.append((r["id"],r["resource_id"],m.group(1),tail[-34:]))
        rids.add(r["resource_id"])
print("\n全库 stem 尾部页眉页脚: %d 题 / %d 卷"%(len(hit),len(rids)))
for h in hit[:10]: print("  #%d rid%d [%s] …%s"%h)
