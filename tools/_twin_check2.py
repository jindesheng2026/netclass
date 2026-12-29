# -*- coding: utf-8 -*-
import sqlite3, csv, glob, sys
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
print("#1260181 答案:", repr(cur.execute("select answer from questions where id=1260181").fetchone()[0]))
print("同 fp 副本:", cur.execute("select q.id,q.answer from questions q join question_fp f on f.qid=q.id where f.fp=(select fp from question_fp where qid=1260181)").fetchall())
print("== 池内缺答案（搬完后）")
tot = 0
for s, n, a in cur.execute("""select r.subject,count(*),sum(q.has_answer=1) from questions q join resources r on r.id=q.resource_id
   where q.pickable=1 group by r.subject order by 2 desc"""):
    print("  %-3s 池 %7d 缺 %7d" % (s, n, n-(a or 0))); tot += n-(a or 0)
print("  合计缺", tot)
# 补全日志的科目/题型列
log = sorted(glob.glob(r"E:\jin\netclass\data\backup\_twin_fill_*.csv"))[-1]
rows = list(csv.DictReader(open(log, encoding="utf-8-sig")))
ids = [int(r["qid"]) for r in rows]
info = {qid: (s, t) for qid, s, t in cur.execute("select q.id,r.subject,q.qtype from questions q join resources r on r.id=q.resource_id where q.id in (%s)" % ",".join("?"*len(ids)), ids)}
with open(log, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["qid","src_qid","old_answer","old_analysis_len","new_answer","new_analysis_len","subject","qtype"])
    for r in rows:
        s, t = info.get(int(r["qid"]), ("", ""))
        w.writerow([r["qid"], r["src_qid"], r["old_answer"], r["old_analysis_len"], r["new_answer"], r["new_analysis_len"], s, t])
print("日志补全:", log)
