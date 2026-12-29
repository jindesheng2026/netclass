# -*- coding: utf-8 -*-
"""补救：fix_trim 中截断后仍残留卷头/来源/学年残文的 88 条，转出池挂 opt_resid。"""
import sqlite3, csv, json, re, sys, datetime
ROOT = r"E:\jin\netclass"; sys.path.insert(0, ROOT)
DB = r"E:\jin\netclass\data\app.db"
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
now = datetime.datetime.now().isoformat(timespec="seconds")

rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\struct_pool_action_20261217_1335.csv", encoding="utf-8-sig")))
tr = [r for r in rows if r["action"] == "fix_trim"]
RESID = re.compile(r"(19|20)\d{2}[-—年]|学年|期中|期末|单元测试|第[一二三四五六七八九十\d]+章|本大题|每小题|答题卡|评卷人|【来源|来源[:：]|（学生版）|（解析版）|考点卷|专题\s*\d|分层练习|提升卷|易错题|思路解析|思路分析|故选|故答案为")

bad = []
for r in tr:
    o = con.execute("select options,pickable from questions where id=?", (r["qid"],)).fetchone()
    try: opts = json.loads(o[0] or "[]")
    except Exception: continue
    tail = " ".join(str(x) for x in opts[-2:])
    if RESID.search(tail[-50:]) and o[1] == 1:
        bad.append((int(r["qid"]), int(r["rid"]), r["detail"]))

print("残留未清在池", len(bad))
if APPLY:
    for qid, rid, detail in bad:
        con.execute("update questions set pickable=0 where id=?", (qid,))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
            VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET active=1,
            detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source""",
            (qid, rid, "opt_resid", 2, detail[:200], now, "struct_scan"))
        con.execute("insert into q_review_log(qid,rid,code,action,detail,uid,at) values (?,?,?,?,?,?,?)",
                    (qid, rid, "S6", "trim_fail_out", "截尾后仍残卷头/来源，出池待复核", "struct_scan", now))
    con.commit()
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("在池", q1("select sum(pickable) from questions"),
          "| 在池带flag", q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""))
con.close()