# -*- coding: utf-8 -*-
"""#6 六类结构问题分桶写库 —— 先 --dry 复核，再 --apply
口径（用户已确认）：
  fix_trim  选项尾残文：可截尾写回；截后过短转出池挂 opt_resid
  fix_sup   科学记数法：c_sci_sup patch 改上标放行
  out_nulled 答案抄题干：清答案、has_answer=0、pickable=0、挂 ans_is_stem
  out_bad   选项图堆题干：pickable=0、挂 opt_stack
  reparse_img 缺题图：留池挂 reparse_img，不踢池
  review    小桶：pickable=0、挂原 flag
旧值入 _warn_bak，动作写 q_review_log。
"""
import sqlite3, csv, sys, os, json, datetime, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = r"E:\jin\netclass\data\app.db"
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

LEDGER = r"E:\jin\netclass\data\export\struct_pool_action_20261217_1335.csv"
rows = list(csv.DictReader(open(LEDGER, encoding="utf-8-sig")))
now = datetime.datetime.now().isoformat(timespec="seconds")
CNT = collections.Counter()
ACTIONS = []  # apply 执行明细

def bak(qid, field, old):
    con.execute("insert into _warn_bak(qid,field,old_len,old,at) values (?,?,?,?,?)",
                (qid, field, len(old or ""), old, now))

def set_flag(qid, rid, flag, sev, detail):
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1)
        ON CONFLICT(qid,flag) DO UPDATE SET active=1,rid=excluded.rid,sev=excluded.sev,
        detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source""",
        (qid, rid, flag, sev, detail[:200], now, "struct_scan"))

def log(qid, rid, code, action, detail):
    con.execute("insert into q_review_log(qid,rid,code,action,detail,uid,at) values (?,?,?,?,?,?,?)",
                (qid, rid, code, action, detail[:200], "struct_scan", now))

for r in rows:
    qid = int(r["qid"]); rid = int(r["rid"]); flag = r["flag"]; act = r["action"]
    row = con.execute("select stem,options,answer,analysis,has_answer,pickable from questions where id=?",
                      (qid,)).fetchone()
    if not row: continue
    stem, options, answer, analysis, ha, pk = row

    if act == "fix_trim":
        try: opts = json.loads(options or "[]")
        except Exception: opts = []
        out, changed, fail = [], False, False
        for t in opts:
            t = str(t or "")
            m = qa._OPT_RESID_D.search(t) or qa._OPT_RESID_B.search(t)
            if m:
                cut = t[:m.start()].rstrip(" ，,；;：:、")
                if len(cut.strip()) < 2:
                    fail = True; out.append(t); continue
                t = cut; changed = True
            out.append(t)
        if fail and not changed:  # 截后过短 → 出池
            CNT["trim_fail_out"] += 1
            if APPLY:
                bak(qid, "options", options)
                con.execute("update questions set pickable=0 where id=?", (qid,))
                set_flag(qid, rid, "opt_resid", 2, r["detail"])
                log(qid, rid, "S6", "opt_resid_out", "截尾后过短，出池待复核")
            continue
        if changed:
            CNT["trim_ok"] += 1
            if APPLY:
                bak(qid, "options", options)
                con.execute("update questions set options=? where id=?", (json.dumps(out, ensure_ascii=False), qid))
                log(qid, rid, "S6", "fix_trim", "选项尾残文截尾")
        continue

    if act == "fix_sup":
        q = {"stem": stem or "", "options": options or "", "answer": answer or "",
             "analysis": analysis or ""}
        res = qa.c_sci_sup(q, None)
        if isinstance(res, dict) and res.get("patch"):
            CNT["sup_ok"] += 1
            if APPLY:
                p = res["patch"]
                for fld, old in (("stem", stem), ("options", options), ("answer", answer), ("analysis", analysis)):
                    if p[fld] != old: bak(qid, fld, old)
                con.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",
                            (p["stem"], p["options"], p["answer"], p["analysis"], qid))
                log(qid, rid, "S6", "fix_sup", res["detail"])
        else:
            CNT["sup_skip"] += 1
        continue

    if act == "out_nulled":
        CNT["nulled"] += 1
        if APPLY:
            bak(qid, "answer", answer)
            con.execute("update questions set answer='', has_answer=0, pickable=0 where id=?", (qid,))
            set_flag(qid, rid, "ans_is_stem", 1, r["detail"])
            log(qid, rid, "S6", "out_nulled", "答案=题干复述，清答案出池")
        continue

    if act == "out_bad":
        CNT["stack"] += 1
        if APPLY:
            con.execute("update questions set pickable=0 where id=?", (qid,))
            set_flag(qid, rid, "opt_stack", 0, r["detail"])
            log(qid, rid, "S6", "out_bad", "选项图堆题干，结构残缺出池")
        continue

    if act == "reparse_img":
        CNT["reparse"] += 1
        if APPLY:
            set_flag(qid, rid, "reparse_img", 1, r["detail"])
            log(qid, rid, "S6", "reparse_img", "题干提及图但全文无图引用，待回原卷补图")
        continue

    # review 小桶出池
    CNT["review_out"] += 1
    if APPLY:
        con.execute("update questions set pickable=0 where id=?", (qid,))
        set_flag(qid, rid, flag, int(r["sev"] or 2), r["detail"])
        log(qid, rid, "S6", "review_out", "小桶结构问题出池待复核")

if APPLY:
    con.commit()
    print("APPLY 完成")
else:
    print("DRY（未写库）")

for k, v in CNT.most_common(): print(f"  {k:14s} {v}")

if APPLY:
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("在池", q1("select sum(pickable) from questions"),
          "| 在池带flag", q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""))
con.close()