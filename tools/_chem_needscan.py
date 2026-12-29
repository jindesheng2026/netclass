# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s, a=(): c.execute(s, a).fetchall()

print("=== 化学 工艺流程/科普阅读：无答案的候补题")
for sub in ("工艺流程","科普阅读","综合计算","实验探究"):
    r = q("""SELECT COUNT(*), COUNT(DISTINCT r.id) FROM questions q JOIN resources r ON r.id=q.resource_id
             WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub=?
             AND q.has_answer=0 AND q.pickable=1 AND COALESCE(trim(r.dup_of),'')=''""", (sub,))
    tot = q("SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub=?", (sub,))[0][0]
    print(f"  {sub}: 全量初中 {tot}，其中无答案 {r[0][0]} 条 / {r[0][1]} 份卷")

print("\n=== 这些无答案候补集中在哪些卷（工艺流程 top8）")
for r in q("""SELECT r.id, r.question_count, substr(r.name,1,38), COUNT(q.id) FROM questions q JOIN resources r ON r.id=q.resource_id
             WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub='工艺流程'
             AND q.has_answer=0 AND q.pickable=1 AND COALESCE(trim(r.dup_of),'')=''
             GROUP BY r.id ORDER BY 4 DESC LIMIT 8"""):
    print(f"   {r[0]} [{r[1]}题] {r[3]}条 | {r[2]}")

print("\n=== 这 8 份卷有没有同目录的答案版（能配对补答案的）")
for r in q("""SELECT r.id, r.path, r.parse_status, r.src_noans FROM resources r WHERE r.id IN
             (SELECT r2.id FROM questions q JOIN resources r2 ON r2.id=q.resource_id
              WHERE r2.subject='化学' AND q.qtype='solve' AND r2.stage='初中' AND q.sub='工艺流程'
              AND q.has_answer=0 AND q.pickable=1 AND COALESCE(trim(r2.dup_of),'')=''
              GROUP BY r2.id ORDER BY COUNT(q.id) DESC LIMIT 5)"""):
    print("  ", r[0], r[2], "src_noans=", r[3], "|", (r[1] or "")[-60:])
