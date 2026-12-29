import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
fp = set(r[0] for r in c.execute("select qid from question_fp"))
print("question_fp 行数", len(fp), "｜ 题目总数", q("select count(*) from questions"))
noans = [r[0] for r in c.execute("select id from questions where coalesce(has_answer,0)=0")]
have = [r[0] for r in c.execute("select id from questions where has_answer=1")]
print("无答案题 %d，其中有指纹 %d（缺 %d）" % (len(noans), sum(1 for i in noans if i in fp), sum(1 for i in noans if i not in fp)))
print("有答案题 %d，其中有指纹 %d" % (len(have), sum(1 for i in have if i in fp)))
