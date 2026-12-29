# -*- coding: utf-8 -*-
"""按 PDF 矢量线还原 #1932615：根号在文字层缺失，用横线覆盖范围重建"""
import sqlite3, json, time, os
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
r=con.execute("select * from questions where id=1932615").fetchone()
bak={"id":r["id"],"stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"]}
os.makedirs(r"E:\jin\netclass\data\backup", exist_ok=True)
p=r"E:\jin\netclass\data\backup\_q1932615_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份:", p)

stem = "下列二次根式中，与 √(3x) 是同类二次根式的是（　）"
opts = ["√((x)/(3))", "√(3)x", "3√(x)", "√(3x²)"]
ana = ("解：A．√((x)/(3)) = (√(3x))/(3)，被开方数为 3x，与 √(3x) 是同类二次根式，符合题意；\n"
       "B．√(3)x 的被开方数为 3，不是同类二次根式；\n"
       "C．3√(x) 的被开方数为 x，不是同类二次根式；\n"
       "D．√(3x²) = x√(3)，被开方数为 3，不是同类二次根式．\n"
       "故选：A．\n"
       "本题考查同类二次根式的定义：把几个二次根式化成最简二次根式后，若被开方数相同，"
       "就把这几个二次根式叫做同类二次根式．")
con.execute("update questions set stem=?, options=?, analysis=? where id=1932615",
            (stem, json.dumps(opts, ensure_ascii=False), ana))
con.commit()
print("已更新")
print(con.execute("select stem,options from questions where id=1932615").fetchone()[1])
con.close()
