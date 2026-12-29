# -*- coding: utf-8 -*-
# D509 扁条示意图命中清单导出（只读 dry）。
# A/B 桶 d509_imgbar_A/B.csv 已是全库粗扫（带图提示、h<80、ratio>=2.5、pw>=150、ink>=0.75），
# 这里复算 app.py D509 前置放行闸门：整题图<=3、非 wmf 公式对象、非 f 前缀裁图、
# 位图 150<=pw<1000、ph<80、ratio>=2.5、ink>=0.75、color<0.20（剔水印/站标/标题彩条）。
import sys, os, csv, json, re, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import app as A

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export"

con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row

hit, reject = [], []
for tag, fn0 in [("A", "d509_imgbar_A.csv"), ("B", "d509_imgbar_B.csv")]:
    rows = list(csv.reader(open(os.path.join(OUT, fn0), encoding="utf-8-sig")))[1:]
    for x in rows:
        qid = int(x[0]); rid = x[1]
        r = con.execute("SELECT stem, images, pickable FROM questions WHERE id=?", (qid,)).fetchone()
        if not r:
            continue
        try:
            im = json.loads(r["images"] or "[]")
        except Exception:
            continue
        if not im:
            continue
        stem, fn = r["stem"] or "", im[0]
        pw, ph = A._img_px(rid, fn)
        if not (A._figure_hint(stem) and len(re.findall(A.IMG_RE, stem)) <= 3):
            continue
        if A._wmf_is_formula(rid, fn) or re.match(r"^f\d+_\d+_\d+\.png$", fn):
            continue
        if not (150 <= pw < 1000 and ph < 80 and pw / float(ph or 1) >= 2.5):
            continue
        seg, ink = A._img_ink(rid, fn)
        color = A._img_color(rid, fn)
        rec = dict(id=qid, rid=rid, pickable=r["pickable"], w=pw, h=ph,
                   ratio=round(pw / ph, 1), segs=seg, ink=round(ink, 2),
                   color=round(color, 3), bucket=tag, fn=fn, stem=(stem or "")[:120])
        if ink >= 0.75 and color < 0.20:
            hit.append(rec)
        else:
            reject.append(rec)

def dump(name, recs):
    with open(os.path.join(OUT, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "rid", "pickable", "bucket", "w", "h", "ratio", "segs",
                    "ink", "color", "fn", "stem"])
        for r in recs:
            w.writerow([r["id"], r["rid"], r["pickable"], r["bucket"], r["w"], r["h"],
                        r["ratio"], r["segs"], r["ink"], r["color"], r["fn"], r["stem"]])

dump("d509_hit_fig.csv", hit)
dump("d509_hit_reject_ink.csv", reject)
print("命中 D509 扁条示意图:", len(hit), "（在池", sum(1 for r in hit if r["pickable"]),
      "池外", sum(1 for r in hit if not r["pickable"]), ")")
print("未放行（ink<0.75 留白 / color>=0.20 彩条）:", len(reject))
con.close()
