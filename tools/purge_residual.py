# -*- coding: utf-8 -*-
"""#8 清孤儿残留 + 删池外剩余坏题
A. 删除 flag ∈ {img_head_unfixed, issue_r02, issue_r07_block} 的池外题（连带关联记录）。
B. 清脏索引表孤儿（questions 已不存在的行）：quality_flags / qc_baseline / question_fp /
   manual_block / q_issue_tags / q_report / question_clean_archive / golden_truth / answers。
   q_review_log 属审计日志，本次保留。
图片文件不删。--dry 默认只读统计；--apply 执行。
"""
import sqlite3, csv, sys, os, datetime

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

RESID = ("img_head_unfixed", "issue_r02", "issue_r07_block")
il = ",".join("'%s'" % x for x in RESID)

# A. 待删题
qids = [r[0] for r in con.execute(f"""select distinct q.id from questions q
  join quality_flags f on f.qid=q.id where q.pickable=0 and f.active=1 and f.flag in ({il})""")]
print("A. 待删池外坏题", len(qids))
for f, c in con.execute(f"""select f.flag,count(*) from quality_flags f join questions q on q.id=f.qid
  where q.pickable=0 and f.active=1 and f.flag in ({il}) group by f.flag"""):
    print("   ", f, c)

REL = {"quality_flags":"qid","q_review_log":"qid","qc_baseline":"qid","question_fp":"qid",
"manual_block":"qid","q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
"golden_truth":"qid","answers":"question_id"}

# 孤儿统计（B）
print("B. 各表孤儿（questions 已不存在）")
for t, col in REL.items():
    dang = con.execute(f"""select count(*) from {t} x where not exists (select 1 from questions q where q.id=x.{col})""").fetchone()[0]
    print(f"   {t:24s} {dang}")

# 导出 A 清单
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(ROOT, "data", "export", f"purge_residual_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid","rid","qtype","flag","has_answer","stem","options","answer","analysis","images"])
    for i in range(0, len(qids), 500):
        b = qids[i:i+500]; h = ",".join("?" for _ in b)
        for qid, rid, qtype, stem, opts, ans, anl, img, ha in con.execute(
            f"""select id,resource_id,qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
              from questions where id in ({h})""", b):
            flags = [x[0] for x in con.execute("select flag from quality_flags where qid=? and active=1", (qid,))]
            w.writerow([qid, rid, qtype, "|".join(flags), ha,
                        (stem or "").replace("\n"," "), (opts or "").replace("\n"," "),
                        (ans or "").replace("\n"," "), (anl or "").replace("\n"," "), img or ""])
print("清单", out)

if APPLY:
    now = datetime.datetime.now().isoformat(timespec="seconds")
    # A. 删题 + 关联
    for i in range(0, len(qids), 1000):
        b = qids[i:i+1000]; h = ",".join("?" for _ in b)
        for t, col in REL.items():
            con.execute(f"delete from {t} where {col} in ({h})", b)
        con.execute(f"delete from questions where id in ({h})", b)
    con.commit()
    print("A. 已删题", len(qids))

    # B. 清脏索引孤儿（q_review_log 除外）
    ORPHAN = {t: col for t, col in REL.items() if t != "q_review_log"}
    for t, col in ORPHAN.items():
        n = con.execute(f"""delete from {t} where not exists (select 1 from questions q where q.id={t}.{col})""").rowcount
        print("   清孤儿", t, n)
    con.commit()

    q1 = lambda s: con.execute(s).fetchone()[0]
    print("剩余总题", q1("select count(*) from questions"),
          "| 在池", q1("select count(*) from questions where pickable=1"),
          "| 池外", q1("select count(*) from questions where pickable=0"))
    # 复核残留孤儿
    for t, col in ORPHAN.items():
        dang = con.execute(f"""select count(*) from {t} where not exists (select 1 from questions q where q.id={t}.{col})""").fetchone()[0]
        print("   复核孤儿", t, dang)
con.close()