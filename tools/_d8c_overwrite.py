# -*- coding: utf-8 -*-
"""94 卷同名异卷：旧卷题数/答案数/引用情况 vs 新卷，判断能否覆盖"""
import csv, sqlite3, json, collections

F = r"data\export\D7A_最终判定_20261209_150537.csv"
rows = [r for r in csv.DictReader(open(F, encoding="utf-8-sig"))
        if r["kind"] == "paper" and r["same"] == "同名异卷"]

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row

# 引用索引
ref_exam = {}
for r in c.execute("SELECT resource_id, COUNT(*) n FROM exams WHERE resource_id IS NOT NULL GROUP BY resource_id"):
    ref_exam[r["resource_id"]] = r["n"]
qid_exam = collections.Counter()
for r in c.execute("SELECT resource_id, question_ids FROM exams WHERE question_ids IS NOT NULL"):
    try:
        for qid in json.loads(r["question_ids"] or "[]"):
            qid_exam[qid] += 1
    except Exception:
        pass
qid_draft = collections.Counter()
for r in c.execute("SELECT question_ids FROM paper_drafts WHERE question_ids IS NOT NULL"):
    try:
        for qid in json.loads(r["question_ids"] or "[]"):
            qid_draft[qid] += 1
    except Exception:
        pass
qid_make = collections.Counter()
for r in c.execute("SELECT question_ids FROM make_papers WHERE question_ids IS NOT NULL"):
    try:
        for qid in json.loads(r["question_ids"] or "[]"):
            qid_make[qid] += 1
    except Exception:
        pass

out = []
for r in rows:
    nm = r["name"]
    old = None
    for ext in (".pdf", ".docx", ".doc", ""):
        old = c.execute("SELECT id,question_count,answer_count,path FROM resources WHERE name=? "
                        "ORDER BY id DESC LIMIT 1", (nm + ext,)).fetchone()
        if old:
            break
    o = dict(old) if old else {}
    qidref = 0
    if old:
        qidref = sum(qid_exam[x["id"]] + qid_draft[x["id"]] + qid_make[x["id"]]
                     for x in c.execute("SELECT id FROM questions WHERE resource_id=?", (old["id"],)))
    out.append(dict(name=nm, new_q=int(r["nq"]), new_a=int(r["nans"]), cov=r["cov"],
                    old_rid=o.get("id"), old_q=o.get("question_count") or 0, old_a=o.get("answer_count") or 0,
                    exam_ref=ref_exam.get(o.get("id"), 0), qid_ref=qidref,
                    old_path=(o.get("path") or "")[:40],
                    new_verdict=r["verdict"], new_same=r["same"]))

print("同名异卷 %d 卷" % len(out))
big = [x for x in out if x["old_q"] > x["new_q"]]
print("旧卷题数 > 新卷题数的：%d 卷（覆盖会丢题）" % len(big))
eq = [x for x in out if x["old_q"] == x["new_q"]]
print("题数相等：%d 卷" % len(eq))
less = [x for x in out if x["old_q"] < x["new_q"]]
print("旧卷题数 < 新卷（欠切）：%d 卷" % len(less))
used = [x for x in out if x["exam_ref"] or x["qid_ref"]]
print("被考试/草稿/成卷引用过的：%d 卷" % len(used))
print("旧卷总题 %d，新卷总题 %d" % (sum(x["old_q"] for x in out), sum(x["new_q"] for x in out)))
print("旧卷总答案 %d，新卷总答案 %d" % (sum(x["old_a"] for x in out), sum(x["new_a"] for x in out)))
print("\n被引用卷：")
for x in used:
    print("  %-40s 旧rid%-7s 旧题%-3d 考试%-2d 题引用%-3d" % (x["name"][:38], x["old_rid"], x["old_q"], x["exam_ref"], x["qid_ref"]))
print("\n旧卷题数远超新卷（丢题风险最大，前10）：")
for x in sorted(out, key=lambda y: -(y["old_q"] - y["new_q"]))[:10]:
    print("  %-40s 旧%-3d → 新%-3d  cov %s" % (x["name"][:38], x["old_q"], x["new_q"], x["cov"]))
