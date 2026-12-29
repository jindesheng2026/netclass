# -*- coding: utf-8 -*-
"""#11 复判结果写库（先 --dry 复核，再 --apply）。

读最新 img_rejudge_*.csv，分档处置：
  DEL 桶：池外题物理删除 + 清关联；在池题转池外、挂硬坏 flag、摘除 reparse_img
  FIX 桶：挂 opt_resid 待截尾修复，reparse_img 保留（叠加，缺图线索不丢）
  WARN / pure：不动，保留 reparse_img
旧值入 _warn_bak，动作写 q_review_log。
"""
import sqlite3, csv, sys, os, glob, datetime, collections

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

REL = {"quality_flags": "qid", "q_review_log": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid", "answers": "question_id"}

DEL_FLAGS = {"relic_stem", "opt_stack", "anl_swallow", "opt_bad", "stem_garbled", "stem_ans_block",
             "mix_opt", "ans_is_stem", "img_missing", "sqrt_hole", "footer", "stem_next_q", "fffd",
             "ans_leak", "stem_has_ans", "stem_tail_title", "analysis_mixed", "img_head",
             "empty_stem", "bare_stem", "stem_tail_open", "ans_empty_bracket"}

src = sorted(glob.glob(os.path.join(ROOT, "data", "export", "img_rejudge_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
now = datetime.datetime.now().isoformat(timespec="seconds")
CNT = collections.Counter()


def bak(qid, field, old):
    con.execute("insert into _warn_bak(qid,field,old_len,old,at) values (?,?,?,?,?)",
                (qid, field, len(old or ""), old, now))


def set_flag(qid, rid, flag, sev, detail):
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1)
        ON CONFLICT(qid,flag) DO UPDATE SET active=1,rid=excluded.rid,sev=excluded.sev,
        detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source""",
        (qid, rid, flag, sev, (detail or "")[:200], now, "img_rejudge"))


def clear_reparse(qid):
    con.execute("update quality_flags set active=0 where qid=? and flag='reparse_img'", (qid,))


def log(qid, rid, code, action, detail):
    con.execute("insert into q_review_log(qid,rid,code,action,detail,uid,at) values (?,?,?,?,?,?,?)",
                (qid, rid, code, action, (detail or "")[:200], "img_rejudge", now))


del_out, del_pool, fix = [], [], []
for r in rows:
    qid, rid = int(r["qid"]), int(r["rid"])
    if r["class"] == "bad" and r["bucket"] == "DEL":
        if r["pool"] == "out":
            del_out.append(qid)
        else:
            del_pool.append((qid, rid, r["flags"]))
    elif r["class"] == "bad" and r["bucket"] == "FIX":
        fix.append((qid, rid, r["flags"]))

print(f"DEL 池外删除 {len(del_out)} | DEL 在池转外 {len(del_pool)} | FIX 挂标 {len(fix)}")

if APPLY:
    # 1. DEL 池外物理删除（先清关联，再删题面）
    for i in range(0, len(del_out), 1000):
        b = del_out[i:i + 1000]; h = ",".join("?" for _ in b)
        for t, col in REL.items():
            con.execute(f"delete from {t} where {col} in ({h})", b)
        con.execute(f"delete from questions where id in ({h})", b)
    CNT["del_out"] += len(del_out)

    # 2. DEL 在池：转池外、挂硬坏 flag、摘 reparse_img
    for qid, rid, flags in del_pool:
        row = con.execute("select pickable from questions where id=?", (qid,)).fetchone()
        if not row:
            continue
        bak(qid, "pick", str(row[0]))
        hard = [f for f in flags.split(";") if f in DEL_FLAGS] or ["stem_next_q"]
        con.execute("update questions set pickable=0 where id=?", (qid,))
        set_flag(qid, rid, hard[0], 1, "IMG 复判混入结构坏：%s" % flags)
        clear_reparse(qid)
        log(qid, rid, "S11", "del_pool_out", "结构坏题转池外挂标")
    CNT["del_pool"] += len(del_pool)

    # 3. FIX：挂 opt_resid，保留 reparse_img
    for qid, rid, flags in fix:
        set_flag(qid, rid, "opt_resid", 2, "IMG 复判：选项尾残文待截尾修复")
        log(qid, rid, "S11", "fix_opt_resid", "选项残文归入 FIX 待修")
    CNT["fix"] += len(fix)

    con.commit()
    print("APPLY 完成")
else:
    print("DRY（未写库）")

for k, v in CNT.most_common():
    print(f"  {k:12s} {v}")

if APPLY:
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("剩余总题", q1("select count(*) from questions"),
          "| 在池", q1("select count(*) from questions where pickable=1"),
          "| 池外", q1("select count(*) from questions where pickable=0"))
    # DEL 残留复核
    left = 0
    for i in range(0, len(del_out), 2000):
        b = del_out[i:i + 2000]; h = ",".join("?" for _ in b)
        left += con.execute(f"select count(*) from questions where id in ({h})", b).fetchone()[0]
    print("DEL 残留", left)
con.close()
