# -*- coding: utf-8 -*-
"""D422 扫描：题干里混入【标答】/【答案】/【解析】等标记；题干过短但解析长"""
import sqlite3, re, collections

DB = r"E:\jin\netclass\data\app.db"
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")

con = sqlite3.connect(DB)
rows = con.execute("select id,qtype,stem,coalesce(answer,''),coalesce(analysis,''),has_answer from questions").fetchall()

mk_hit = []
for qid, t, st, a, an, ha in rows:
    if not st:
        continue
    m = MK.search(st)
    if m:
        mk_hit.append((qid, t, st, a, an, ha, m.start()))

print("题干含【..】标记 题数", len(mk_hit))
print("  其中 answer 为空", sum(1 for x in mk_hit if not x[3].strip()))
print("  其中 answer 非空", sum(1 for x in mk_hit if x[3].strip()))
print("  标记出现位置分布: 0-10%:", sum(1 for x in mk_hit if x[6] < len(x[2]) * 0.1),
      " 尾部10%:", sum(1 for x in mk_hit if x[6] > len(x[2]) * 0.9))
for x in mk_hit[:10]:
    print("----", x[0], x[1], "ans=", repr(x[3][:30]), "pos", x[6], "/", len(x[2]))
    print("  STEM:", repr(x[2][max(0, x[6] - 60):x[6] + 90]))

# 题干过短 + 解析长
short = [(q, t, st, a, an) for q, t, st, a, an, ha in rows if st and len(st.strip()) < 40 and len((an or "")) > 250]
print("\n题干<40 且 解析>250:", len(short))
for x in short[:8]:
    print("----", x[0], x[1], "stemlen", len(x[2].strip()))
    print("  STEM:", repr(x[2][:80]))
    print("  ANA :", repr(x[4][:80]))
