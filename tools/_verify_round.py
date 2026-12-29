"""收尾核验：双空格清零情况 + 本轮补答案样本抽检"""
import sqlite3, re
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
for name, sql in [
    ("stem 双空格", "select count(*) from questions where stem like '%  %'"),
    ("stem 双空格 pickable1", "select count(*) from questions where stem like '%  %' and pickable=1"),
    ("answer 双空格", "select count(*) from questions where answer like '%  %'"),
    ("cond_reason 待补", "select count(*) from questions where cond_reason='答案误抓题干，已清空待补'"),
]:
    print("%-22s %d" % (name, c.execute(sql).fetchone()[0]))

print("\n本轮补回的答案抽检 8 条：")
for r in c.execute("""select id, qtype, stem, answer from questions
    where answer is not null and trim(answer)<>'' and has_answer=1
      and cond_reason is null and id in (
        select qid from (select 617720 qid union select 774952 union select 840293 union select 201925
        union select 24889 union select 1017628 union select 160457 union select 172133)
      )"""):
    print("  #%s %s" % (r["id"], r["qtype"]))
    print("     stem  : %s" % (r["stem"] or "")[:70].replace("\n", "⏎"))
    print("     answer: %s" % (r["answer"] or "")[:110].replace("\n", "⏎"))
