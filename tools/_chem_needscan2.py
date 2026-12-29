# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s, a=(): c.execute(s, a).fetchall()
BASE = """FROM questions q JOIN resources r ON r.id=q.resource_id
          WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub=?
          AND q.has_answer=0 AND q.pickable=1 AND COALESCE(trim(r.dup_of),'')=''"""
for sub in ("工艺流程","科普阅读"):
    print(f"=== {sub}")
    tot = q(f"SELECT COUNT(*), COUNT(DISTINCT r.id) {BASE}", (sub,))[0]
    print(f"  无答案候补 {tot[0]} 条 / {tot[1]} 份卷")
    for label, cond in (("卷名带「解析/答案」", "r.name LIKE '%解析%' OR r.name LIKE '%答案%'"),
                        ("src_noans=1（源文件无答案）", "COALESCE(r.src_noans,0)=1"),
                        ("src_noans=0（源有答案未配上）", "COALESCE(r.src_noans,0)=0"),
                        ("quality>=45", "COALESCE(r.quality,0)>=45"),
                        ("quality<45", "COALESCE(r.quality,0)<45")):
        n = q(f"SELECT COUNT(*), COUNT(DISTINCT r.id) {BASE} AND ({cond})", (sub,))[0]
        print(f"    {label}: {n[0]} 条 / {n[1]} 卷")
print()
print("=== src_noans 字段整体含义核对（化学全库）")
for r in q("""SELECT COALESCE(src_noans,-1), parse_status, COUNT(*) FROM resources
              WHERE subject='化学' GROUP BY 1,2 ORDER BY 3 DESC LIMIT 8"""):
    print("  src_noans=", r[0], r[1], r[2])
print()
print("=== 这些无答案卷里，题最多的 5 份（工艺流程+科普）")
for r in q("""SELECT r.id, r.question_count, COALESCE(r.src_noans,-1), COALESCE(r.quality,0), substr(r.name,1,36), COUNT(q.id)
              FROM questions q JOIN resources r ON r.id=q.resource_id
              WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中' AND q.sub IN ('工艺流程','科普阅读')
              AND q.has_answer=0 AND q.pickable=1 AND COALESCE(trim(r.dup_of),'')=''
              GROUP BY r.id ORDER BY 6 DESC LIMIT 5"""):
    print(f"   {r[0]} [{r[1]}题 noans={r[2]} q={r[3]}] {r[5]}条 | {r[4]}")
