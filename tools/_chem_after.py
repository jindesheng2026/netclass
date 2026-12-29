"""化学全量后的整体核账"""
import sqlite3, collections, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("化学资源按状态：")
for r in c.execute("select parse_status, count(*) n from resources where subject='化学' group by parse_status order by n desc"):
    print("  %-10s %d" % (r[0], r[1]))
q = c.execute("""select count(*) n, sum(case when q.has_answer=1 then 1 else 0 end) a,
    sum(case when q.pickable=1 then 1 else 0 end) p
    from questions q join resources r on q.resource_id=r.id where r.subject='化学'""").fetchone()
print("\n化学题 %d，有答案 %d（%.1f%%），可挑 %d（%.1f%%）"
      % (q["n"], q["a"] or 0, 100.0 * (q["a"] or 0) / max(q["n"], 1),
         q["p"] or 0, 100.0 * (q["p"] or 0) / max(q["n"], 1)))
print("题型", collections.Counter(
    r[0] for r in c.execute("""select q.qtype from questions q join resources r on q.resource_id=r.id
        where r.subject='化学'""")).most_common())
SUB = "₀₁₂₃₄₅₆₇₈₉"
hit = sum(c.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
    where r.subject='化学' and instr(q.stem, ?)>0""", (ch,)).fetchone()[0] for ch in SUB)
print("含下标字符的化学题 %d（%.1f%%）" % (hit, 100.0 * hit / max(q["n"], 1)))
print("\n质量分布：")
for r in c.execute("""select case when quality>=90 then '90+' when quality>=80 then '80-89'
    when quality>=60 then '60-79' else '<60' end k, count(*) n
    from resources where subject='化学' and parse_status in ('parsed','noanswer')
    group by k order by k desc"""):
    print("  %-6s %d 卷" % (r[0], r[1]))
