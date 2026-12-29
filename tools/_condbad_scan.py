import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("cond_bad=1 按理由：")
for r in c.execute("select cond_reason, count(*) n from questions where cond_bad=1 group by cond_reason order by n desc limit 14"):
    print("  %-28s %d" % (str(r[0])[:28], r[1]))
print("\ncond_bad=1 总数", c.execute("select count(*) from questions where cond_bad=1").fetchone()[0])
print("cond_reason 非空总数", c.execute("select count(*) from questions where trim(coalesce(cond_reason,''))<>''").fetchone()[0])
print("\n本轮补答案且 cond_bad=1 的题，cond_reason 分布：")
print(c.execute("""select cond_reason, count(*) from questions where cond_bad=1
   and id in (select id from questions where has_answer=1 and trim(coalesce(answer,''))<>'') limit 0""").fetchall())
