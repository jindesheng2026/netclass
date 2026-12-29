# -*- coding: utf-8 -*-
import sys, sqlite3, os
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
def n(sql, *a): return c.execute(sql, a).fetchone()[0]
print("app.db %.1f MB" % (os.path.getsize(DB)/1048576))
for t, in c.execute("select name from sqlite_master where type='table' order by name"):
    try:
        rows = n("select count(*) from %s" % t)
        if rows: print("  %-28s %9d" % (t, rows))
    except Exception as e:
        print("  ", t, e)
print("\n== 数据清洗 ==")
k = c.execute("update resources set dup_of=null where dup_of is not null and dup_of not in (select id from resources)").rowcount
c.commit(); print("dup_of 悬空置空:", k)
print("done 卷 score>total:", n("select count(*) from exams where status='done' and score > total_score + 0.01"))
print("done 卷 total=0:", n("select count(*) from exams where status='done' and coalesce(total_score,0)=0"))
print("q_scores 与 total 不符:", n("select count(*) from exams where q_scores is not null and abs(total_score - (select sum(value) from json_each(exams.q_scores))) > 0.05"))
print("homework 状态:", c.execute("select status, count(*) from homework group by status").fetchall())
print("题库表备份体积行:", [(t, n("select count(*) from %s" % t)) for t in ("question_clean_archive","questions_bak_opts","questions_qc_bak_20261205")])
