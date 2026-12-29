# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s, a=(): c.execute(s, a).fetchall()
POOL = """q.pickable=1 AND q.has_answer=1 AND COALESCE(r.internal_only,0)=0
          AND COALESCE(trim(r.dup_of),'')=''
          AND NOT EXISTS(SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)"""
print("=== 初中化学 solve 可用池（组卷真正能抽到的）")
for r in q(f"""SELECT IFNULL(q.sub,'(未分)'), COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
               WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND {POOL}
               GROUP BY 1 ORDER BY 2 DESC"""):
    print("  ", r[0], r[1])
print("\n=== 初中物理 solve 可用池")
for r in q(f"""SELECT IFNULL(q.sub,'(未分)'), COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
               WHERE r.subject='物理' AND q.qtype='solve' AND r.stage='初中' AND {POOL}
               GROUP BY 1 ORDER BY 2 DESC"""):
    print("  ", r[0], r[1])
print("\n=== 疑似答案题干在池里的数量（以（1）开头且<260字）")
for subj in ("化学","物理"):
    n = q(f"""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
              WHERE r.subject=? AND q.qtype='solve' AND {POOL}
              AND substr(trim(q.stem),1,2) IN ('（1','(1') AND length(q.stem)<260""", (subj,))[0][0]
    tot = q(f"SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject=? AND q.qtype='solve' AND {POOL}", (subj,))[0][0]
    print(f"  {subj} 池内 {tot}，其中疑似答案 {n} ({100*n/max(tot,1):.1f}%)")
print("\n=== 这些疑似答案题分别来自哪些卷（化学 top6）")
for r in q(f"""SELECT r.id, substr(r.name,1,40), COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
               WHERE r.subject='化学' AND q.qtype='solve' AND {POOL}
               AND substr(trim(q.stem),1,2) IN ('（1','(1') AND length(q.stem)<260
               GROUP BY r.id ORDER BY 3 DESC LIMIT 6"""):
    print("  ", r[0], r[2], "题 |", r[1])
