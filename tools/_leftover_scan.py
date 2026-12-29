# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s, a=(): c.execute(s, a).fetchall()

print("=== 1 题干像答案（化学 vs 物理 solve）")
for subj in ("化学","物理"):
    n_all = q("SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject=? AND q.qtype='solve'", (subj,))[0][0]
    n_ans = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                 WHERE r.subject=? AND q.qtype='solve'
                 AND length(q.stem)>=8 AND substr(trim(q.stem),1,2) IN ('（1','(1')
                 AND length(q.stem)<260""", (subj,))[0][0]
    n_ans2 = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                  WHERE r.subject=? AND q.qtype='solve'
                  AND (length(q.stem)-length(replace(q.stem,'分）','')))/2 >= 1
                  AND (length(q.stem)-length(replace(q.stem,'分)','')))/2 >= 1""", (subj,))[0][0]
    print(f"  {subj} solve {n_all}  以（1）开头且短={n_ans}  含「N 分）」={n_ans2}")

print("\n=== 2 化学 solve sub 未分 & 各类型抽题可用量（初中、有答案、pickable）")
for r in q("""SELECT q.sub, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
              WHERE r.subject='化学' AND q.qtype='solve' AND q.pickable=1 AND q.has_answer=1
              AND COALESCE(r.internal_only,0)=0 AND COALESCE(trim(r.dup_of),'')=''
              AND NOT EXISTS(SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)
              GROUP BY 1 ORDER BY 2 DESC"""):
    print("  ", r[0] or "(未分)", r[1])

print("\n=== 3 改标后的四条物理卷在「严格池」的题量（quality>=45）")
for rid in (16724,11671,11722,29389):
    r = q("""SELECT r.quality, r.dup_of, COUNT(q.id) FROM resources r LEFT JOIN questions q ON q.resource_id=r.id
             WHERE r.id=? GROUP BY 1,2""", (rid,))
    print("  ", rid, "quality/dup_of/题数:", r[0] if r else None)

print("\n=== 4 全库题干缺失/极短")
print("  题干缺失:", q("SELECT COUNT(*) FROM questions WHERE stem LIKE '（题干缺失%'")[0][0])
print("  stem 空或<6 字:", q("SELECT COUNT(*) FROM questions WHERE length(COALESCE(stem,''))<6")[0][0])

print("\n=== 5 pool_block 现状")
print("  有效出池:", q("SELECT COUNT(*) FROM pool_block WHERE COALESCE(active,1)=1")[0][0], " 总记录:", q("SELECT COUNT(*) FROM pool_block")[0][0])

print("\n=== 6 各科 solve 未分比例")
for r in q("""SELECT r.subject, COUNT(*), SUM(CASE WHEN q.sub IS NULL OR q.sub='' THEN 1 ELSE 0 END)
              FROM questions q JOIN resources r ON r.id=q.resource_id
              WHERE q.qtype='solve' AND r.subject IN ('物理','化学') GROUP BY 1"""):
    print("  ", r[0], "总", r[1], "未分", r[2], f"{100*r[2]/r[1]:.1f}%")
