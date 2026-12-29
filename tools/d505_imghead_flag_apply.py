# -*- coding: utf-8 -*-
"""D505 img_head 断头在池题补挂缺口留痕：解析内公式图 IMG 未闭合，图未落地/名被切。
回源补图不可行（前序已验证错绑风险），题干完好留档，不删不改池别。active=0 留痕。用法 --dry|--apply"""
import sqlite3, re, os, sys, datetime
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
IMG_OK = re.compile(r"【IMG:[^】\n]{1,160}】")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

heads = {}
for r in con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE pickable=1"):
    for f in ("stem", "options", "answer", "analysis"):
        v = r[f] or ""
        if "【IMG:" in v and v.count("【IMG:") - len(IMG_OK.findall(v)) > 0:
            heads[r["id"]] = r["resource_id"]; break

existing = set(x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE flag='img_head_unfixed'"))
todo = [q for q in heads if q not in existing]
print("断头在池", len(heads), "已有留痕", len(heads)-len(todo), "待挂", len(todo))

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
ins = 0
for q in todo:
    rid = heads[q]
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (q, rid, "img_head_unfixed", 2,
                 "解析内公式图 IMG 标记断头未闭合（图未落地/名被切），回源补图不可行，缺口留档",
                 now, "d505", 0))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (q, rid, "FLAG", "img_head_unfixed",
                                              "IMG断头缺口留档，不回池不删", 2, now))
    ins += 1
con.commit()
print("已挂", ins)
n = con.execute("SELECT count(*) FROM quality_flags WHERE flag='img_head_unfixed'").fetchone()[0]
print("img_head_unfixed 总数", n)
con.close()
