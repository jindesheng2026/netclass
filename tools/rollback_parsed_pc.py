import sqlite3, time
t0=time.time()
c=sqlite3.connect("data/app.db", timeout=90)
c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=NORMAL")
c.execute("ATTACH DATABASE 'data/app_before_reparse_pc.db' AS bk")
SEL=("FROM bk.resources WHERE bk.resources.stage='初中' AND bk.resources.subject IN ('物理','化学') "
     "AND bk.resources.dup_of IS NULL AND bk.resources.parse_status='parsed'")
n_before=c.execute("select count(*) from questions").fetchone()[0]
c.execute("DELETE FROM questions WHERE resource_id IN (SELECT bk.resources.id "+SEL+")")
c.execute("INSERT INTO questions SELECT * FROM bk.questions WHERE resource_id IN (SELECT bk.resources.id "+SEL+")")
c.execute("""UPDATE resources SET
    parse_status=(SELECT bk.resources.parse_status %s),
    question_count=(SELECT bk.resources.question_count %s),
    answer_count=(SELECT bk.resources.answer_count %s),
    parse_msg=(SELECT bk.resources.parse_msg %s),
    quality=(SELECT bk.resources.quality %s)
 WHERE id IN (SELECT bk.resources.id %s)""" % ((SEL,)*6))
c.commit()
n_after=c.execute("select count(*) from questions").fetchone()[0]
print("回滚旧 parsed 卷完成 %.1f 秒，全库题数 %d → %d" % (time.time()-t0, n_before, n_after))
print("\n物理化学独立卷现状：")
for k,v in c.execute("select parse_status,count(*) from resources where stage='初中' and subject in ('物理','化学') and dup_of is null group by 1 order by 2 desc"):
    print("   %-10s %5d" % (k,v))
q=c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.stage='初中' and r.subject in ('物理','化学') and r.dup_of is null").fetchone()[0]
a=c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.stage='初中' and r.subject in ('物理','化学') and r.dup_of is null and q.has_answer=1").fetchone()[0]
print("   题数 %d  有答案 %d" % (q,a))
c.close()
