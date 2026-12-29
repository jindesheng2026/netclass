# -*- coding: utf-8 -*-
"""第1步 dry：看卷首须知/占位题干现在有多少漏进池（pickable=1）"""
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
cands = {
 '答卷前': "instr(stem,'答卷前')>0",
 '作答选择题时': "instr(stem,'作答选择题时')>0",
 '将答案写在答题卡': "instr(stem,'将答案写在答题卡')>0",
 '答案无效': "instr(stem,'答案无效')>0",
 '保持卡面清洁': "instr(stem,'保持卡面清洁')>0",
 '缺考标记': "instr(stem,'缺考标记')>0",
 '考试结束后': "instr(stem,'考试结束后')>0",
 '本卷共': "instr(stem,'本卷共')>0",
 '考生须知': "instr(stem,'考生须知')>0",
 '注意事项': "instr(stem,'注意事项')>0",
 '考生(任意位)': "instr(stem,'考生')>0",
 '占位:题干缺失': "instr(stem,'题干缺失')>0",
 '占位:题干为空': "instr(stem,'题干为空')>0",
 '占位:仅存答案': "instr(stem,'仅存答案')>0",
}
for name, w in cands.items():
    n_all = con.execute("select count(*) from questions where " + w).fetchone()[0]
    n_pick = con.execute("select count(*) from questions where pickable=1 and " + w).fetchone()[0]
    print("%-16s 全库 %6d ｜ 池内 %6d" % (name, n_all, n_pick))
print("\n--- 池内命中抽样（各 2 条）")
for name in ('考生(任意位)', '注意事项', '考试结束后', '本卷共', '占位:题干缺失'):
    rows = con.execute("select id,substr(stem,1,90) s from questions where pickable=1 and " + cands[name] + " limit 2").fetchall()
    print("\n[%s]" % name)
    for r in rows:
        print("   #%s %s" % (r['id'], r['s'].replace("\n", " ")))
con.close()
