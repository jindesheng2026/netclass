# -*- coding: utf-8 -*-
import sqlite3, re, json
DB = r"E:\jin\netclass\data\app.db"
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")
con = sqlite3.connect(DB)
left = 0
for qid, st in con.execute("select id,stem from questions where stem like '%【%】%'"):
    if st and MK.search(st):
        left += 1
print("题干仍含标记", left)
print("txt_reason=题干整段是解析", con.execute("select count(*) from questions where txt_reason='题干整段是解析'").fetchone()[0])
print("pickable=0 总数", con.execute("select count(*) from questions where pickable=0").fetchone()[0])
print("备份行数", con.execute("select count(*) from _d422_stem_bak").fetchone()[0], con.execute("select count(*) from _d422_dead_bak").fetchone()[0])
print("切开后 answer 非空且 has_answer=1", con.execute("select count(*) from _d422_stem_bak b join questions q on q.id=b.id where q.answer<>'' and q.has_answer=1").fetchone()[0])
print("切开后题干为空的", con.execute("select count(*) from _d422_stem_bak b join questions q on q.id=b.id where trim(q.stem)=''").fetchone()[0])
