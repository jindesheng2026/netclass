# -*- coding: utf-8 -*-
import sqlite3, os, json, csv, random, re
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:%s\data\app.db?mode=ro" % ROOT, uri=True)
con.row_factory = sqlite3.Row

rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "export", "d517_blank_recheck.csv"), encoding="utf-8-sig")))
blank = [x for x in rows if x["kind"] == "blank"]
random.seed(21)
samp = random.sample(blank, min(24, len(blank)))

FIG_HINT = re.compile(r"如图|下图|右图|图中|装置|电路|坐标|阴影|数轴|示意|实物|连接实物|图象|图像|几何|三角形|矩形|平行四边形|梯形|圆如图|数轴|统计图|扇形|折线|条形")
for x in samp:
    r = con.execute("SELECT * FROM questions WHERE id=?", (x["qid"],)).fetchone()
    if not r: continue
    stem = r["stem"] or ""
    hint = bool(FIG_HINT.search(stem))
    nimg = len(json.loads(r["images"] or "[]"))
    print("-" * 80)
    print("#%s rid=%s %s 图%d 主体指代=%s" % (r["id"], r["resource_id"], r["qtype"], nimg, hint))
    print("  stem:", repr(stem.replace("\n", " ")[:78]))
    print("  ans :", repr((r["answer"] or "")[:40]))
    print("  ana :", repr((r["analysis"] or "").replace("\n", " ")[:40]))
con.close()
