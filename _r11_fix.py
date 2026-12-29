import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, json
APPLY = "--apply" in sys.argv

NEW = {
1869726: dict(
 qtype="solve",
 stem="如果三角形（顶点标 x，底边两端标 y、z）表示 -4xyz，方框（上排 a、c，下排 b、d）表示 2a^b c^d，求三角形（顶点 m，底边两端 n、2）与方框（上排 n、m，下排 2、3）的乘积的值．",
 answer="-16m^4n^3",
 analysis="由新定义的法则，三角形（顶点 m，底边两端 n、2）表示 -4×m×n×2 = -8mn；方框（上排 n、m，下排 2、3）表示 2×n^2×m^3．\n则 (-8mn)×(2m^3n^2) = -16m^4n^3．\n故答案为 -16m^4n^3．",
 images="[]"),
2148276: dict(
 qtype="choice",
 stem="某班组每天需生产 50 个零件才能在规定的时间内完成一批零件任务，实际上该班组每天比计划多生产了 6 个零件，结果比规定的时间提前 3 天并超额生产 120 个零件，若设该班组要完成的零件任务为 x 个，则可列方程为（　）",
 options=json.dumps(["(x+120)/50 - x/(50+6) = 3","x/50 - x/(50+6) = 3","x/50 - (x+120)/(50+6) = 3","(x+120)/(50+6) - x/50 = 3"],ensure_ascii=False),
 answer="C",
 analysis="设计划每天生产 50 个，完成 x 个需 x/50 天；实际每天生产 50+6=56 个，实际共生产 x+120 个，需 (x+120)/(50+6) 天．\n因结果比规定时间提前 3 天，故 x/50 - (x+120)/(50+6) = 3．\n故选：C．",
 images="[]"),
2089310: dict(
 qtype="choice",
 stem="（23-24 八年级上·四川达州·阶段练习）若 (m-2023)x^(|m|-2023) + (n+4)y^(|n|-3) = 2023 是关于 x，y 的二元一次方程，则（　）",
 options=json.dumps(["m = ±2024，n = ±4","m = -2024，n = ±4","m = ±2024，n = 4","m = -2024，n = 4"],ensure_ascii=False),
 answer="C",
 analysis="由二元一次方程的定义，两个未知项的次数都是 1，且两个未知数的系数都不为 0：\n|m| - 2023 = 1 且 m - 2023 ≠ 0，即 |m| = 2024 且 m ≠ 2023，得 m = ±2024；\n|n| - 3 = 1 且 n + 4 ≠ 0，即 |n| = 4 且 n ≠ -4，得 n = 4．\n故选：C．",
 images="[]"),
}
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    for qid,f in NEW.items():
        if APPLY:
            conn.execute("drop table if exists _q%d_bak"%qid)
            conn.execute("create table _q%d_bak as select * from questions where id=?"%qid,(qid,))
        sets=",".join("%s=?"%k for k in f)
        conn.execute("update questions set "+sets+" where id=?", tuple(list(f.values())+[qid]))
    conn.commit()
    for qid in NEW:
        r=db.q1("select id,qtype,stem,options,answer,analysis,images from questions where id=?",(qid,))
        print("--",qid,r["qtype"],"| ans",repr(r["answer"]),"| opt",(r["options"] or "")[:120],"| img",r["images"])
        print("   stem:",r["stem"][:110])
print("APPLY" if APPLY else "DRY")
