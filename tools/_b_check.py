import sqlite3, sys, re, random
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row

# 1) 二批判废里，题干仍像正常题的（有 ？ 且长度>=30）→ 疑似误杀
rows = c.execute("""select id, stem from questions
  where cond_reason='考试说明非题目' or cond_reason='整段是教辅注记/评分标准'""").fetchall()
sus = [r for r in rows if r["stem"] and ("？" in r["stem"] or "?" in r["stem"]) and len(r["stem"]) >= 40]
print("判废 %d 条，其中含问句且>=40字（疑似误杀）%d 条" % (len(rows), len(sus)))
for r in sus[:6]:
    print("  #%s |%s|" % (r["id"], r["stem"][:90].replace("\n", " / ")))

# 2) 截断后仍残留教辅注记的
NOTE = ["考查内容", "【考点】", "考点：", "思路解析", "思路点拨", "评分标准", "评分说明", "命题立意", "点评：", "答题卡"]
left = c.execute("select id, stem from questions where stem like '%【考点】%' or stem like '%评分标准%' or stem like '%思路点拨%' or stem like '%考查内容%'").fetchall()
print("\n仍含教辅注记 %d 条" % len(left))
for r in left[:6]:
    print("  #%s |%s|" % (r["id"], r["stem"][:80].replace("\n", " / ")))

# 3) 截断后题干过短（<15）
short = c.execute("select id, stem from questions where cond_reason is null and length(stem)<15").fetchall()
print("\n题干<15字 %d 条（含引导语型，参考）" % len(short))

# 4) 随机抽 6 条已截断样本看结尾
sample = c.execute("""select id, length(stem) L, stem from questions
  where pickable=0 and cond_reason is null order by random() limit 6""").fetchall()
print("\n随机样本：")
for r in sample:
    print("  #%s(%d字) 尾…|%s|" % (r["id"], r["L"], r["stem"][-70:].replace("\n", " / ")))
