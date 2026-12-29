# -*- coding: utf-8 -*-
"""#7 物理删除挂坏 flag 的池外题（dry 统计 + 清单导出；--apply 执行删除）
口径：pickable=0 且挂 active 坏 flag（题面/答案/重复类）；无 flag 43.8 万保留。
连带清：quality_flags / q_review_log / q_issue_tags / q_report / qc_baseline /
question_fp / manual_block / question_clean_archive / golden_truth / answers。
图片文件不主动删。
"""
import sqlite3, csv, sys, os, datetime, collections

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

STEM = {"stem_next_q","relic_stem","empty_stem","stem_long","formula_lost_hint","formula_img_pile",
"missing_script","anl_swallow","opt_stack","mix_opt","formula_lost","ans_is_stem","stem_tail_open",
"fffd","img_missing","footer","opt_resid","stem_tail_title","stem_garbled","sqrt_hole",
"stem_ans_block","opt_bad","analysis_mixed","txt_bad","issue_r01_frag","issue_r04","issue_r06_block",
"issue_r01","issue_r09_stem_onlyopt","issue_r06_suspect","pow_mixed"}
ANS = {"answer_nulled","answer_trimmed","ans_paper","ans_empty_bracket","answer_missing","ans_leak",
"ans_unconfirmed","answer_filled_d264","answer_rejected_d264","ans_refilled","issue_r15_ans"}
DUP = {"orig_unverified","dup_in_bank","issue_r15_multians","same_src","issue_r12_dup","d264_reparse"}
BAD = STEM | ANS | DUP
il = ",".join("'%s'" % x for x in BAD)

# 待删集合
qids = [r[0] for r in con.execute(f"""select distinct q.id from questions q
  join quality_flags f on f.qid=q.id where q.pickable=0 and f.active=1 and f.flag in ({il})""")]
print("待删题数", len(qids))

# 分类计数
cat = collections.Counter()
rows = con.execute(f"""select q.id,q.qtype,f.flag from questions q
  join quality_flags f on f.qid=q.id where q.pickable=0 and f.active=1 and f.flag in ({il})""")
for qid, qtype, flag in rows:
    cat["stem" if flag in STEM else "ans" if flag in ANS else "dup"] += 1
print("分类命中(一题多flag重复计):", dict(cat))

# 关联表记录量
REL = {"quality_flags":"qid","q_review_log":"qid","q_issue_tags":"qid","q_report":"qid",
"qc_baseline":"qid","question_fp":"qid","manual_block":"qid","question_clean_archive":"question_id",
"golden_truth":"qid","answers":"question_id"}
print("--- 关联表记录数")
qset = set(qids)
for tbl, col in REL.items():
    try:
        n = con.execute(f"select count(*) from {tbl} where {col} in "
            f"(select q.id from questions q where q.pickable=0 and q.id in (select distinct qid from quality_flags where active=1 and flag in ({il})))").fetchone()[0]
        print(f"  {tbl:24s} {n}")
    except Exception as e:
        print(f"  {tbl:24s} ERR {e}")

# 导出清单
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(ROOT, "data", "export", f"purge_badpool_{stamp}.csv")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid","rid","qtype","flag","has_answer","stem","options","answer","analysis","images"])
    for i in range(0, len(qids), 500):
        ph = ",".join("?" for _ in qids[i:i+500])
        for qid, rid, qtype, stem, opts, ans, anl, img, ha in con.execute(
            f"""select id,resource_id,qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
              from questions where id in ({ph})""", qids[i:i+500]):
            flags = [x[0] for x in con.execute("select flag from quality_flags where qid=? and active=1", (qid,))]
            w.writerow([qid, rid, qtype, "|".join(flags), ha,
                        (stem or "").replace("\n"," "), (opts or "").replace("\n"," "),
                        (ans or "").replace("\n"," "), (anl or "").replace("\n"," "), img or ""])
print("清单", out)

if APPLY:
    now = datetime.datetime.now().isoformat(timespec="seconds")
    DELLOG = {t: col for t, col in REL.items()}
    done = 0
    for i in range(0, len(qids), 1000):
        batch = qids[i:i+1000]
        ph = ",".join("?" for _ in batch)
        # 先清关联表
        for tbl, col in DELLOG.items():
            con.execute(f"delete from {tbl} where {col} in ({ph})", batch)
        con.execute(f"delete from questions where id in ({ph})", batch)
        done += len(batch)
        if done % 5000 == 0:
            con.commit(); print("  已删", done)
    con.commit()
    print("APPLY 完成，删除", done)
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("剩余总题", q1("select count(*) from questions"),
          "| 在池", q1("select count(*) from questions where pickable=1"))
con.close()