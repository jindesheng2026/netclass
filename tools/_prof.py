import sys, time, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
def t(label, sql, args=()):
    t0=time.time(); c.execute(sql,args).fetchone(); print("   %-28s %.0f ms" % (label, (time.time()-t0)*1000))
t("题库总数", "select count(*) from questions")
t("可判分", "select count(*) from questions where has_answer=1 and coalesce(opts_bad,0)=0 and coalesce(cond_bad,0)=0")
t("坏选项", "select count(*) from questions where coalesce(opts_bad,0)=1")
t("缺条件", "select count(*) from questions where coalesce(cond_bad,0)=1")
t("无答案", "select count(*) from questions where coalesce(has_answer,0)=0")
t("有题无答案卷", "select count(*) from resources where answer_count=0 and question_count>0")
t("学员聚合", """select u.id,count(e.id) from users u left join exams e on e.user_id=u.id and e.status='done' where u.role='student' group by u.id""")
