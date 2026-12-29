# -*- coding: utf-8 -*-
import sqlite3, sys, io, datetime
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 目标：id -> {field: new}
plan={
 1749805:{
   "stem":"（雁塔区校级模拟）一个正多边形的外角与其相邻的内角之比为1：4，那么这个多边形的边数为 ．",
 },
 1749801:{
   "stem":"（绥棱县期末）若一个多边形的内角和与外角和之和是1800°，则此多边形是 边形",
 },
 1702090:{
   "stem":"（2022•大庆）不透明的盒中装有三张卡片，编号分别为1，2，3．三张卡片质地均匀，大小、形状完全相同，摇匀后从中随机抽取一张卡片记下编号，然后放回盒中再摇匀，再从盒中随机取出一张卡片，则两次所取卡片的编号之积为奇数的概率为 ．",
   "answer":"(4)/(9)．",
   "analysis":"【分析】画树状图，共有9种等可能的结果，其中两次所取卡片的编号之积为奇数的结果有4种，再由概率公式求解即可．\n【解析】画树状图如下：\n【IMG:p733699_194.png】\n共有9种等可能的结果，其中两次所取卡片的编号之积为奇数的结果有4种，\n∴两次所取卡片的编号之积为奇数的概率为 (4)/(9)，\n故答案为：(4)/(9)．",
 },
 1924192:{
   "stem":"（25-26 九年级上·上海·阶段练习）已知：(a)/(2)=(b)/(3)=(c)/(5)．当 2a+b+3c=44 时，求 a、b、c 的值．",
   "answer":"a＝4，b＝6，c＝10",
   "analysis":"【分析】本题考查了比例的性质．设 (a)/(2)=(b)/(3)=(c)/(5)=k，则 a=2k，b=3k，c=5k，代入 2a+b+3c=44 得到关于 k 的方程，解出 k 的值，进而即可求解．\n【详解】解：设 (a)/(2)=(b)/(3)=(c)/(5)=k，\n则 a=2k，b=3k，c=5k，\n∵ 2a+b+3c=44，\n∴ 2×2k+3k+3×5k=44，\n解得 k=2，\n∴ a=2×2=4，b=3×2=6，c=5×2=10．",
 },
}

cur.execute("""CREATE TABLE IF NOT EXISTS _r89_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

for qid, fields in plan.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not row:
        print("NOT FOUND", qid); continue
    for fld, new in fields.items():
        old=row[fld]
        cur.execute("INSERT INTO _r89_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                    (qid,fld,old,new,ts))
        cur.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(new,qid))
        print(f"#{qid} {fld} 备份并回填")
con.commit()

# 复核
for qid in plan:
    r=cur.execute("SELECT id,stem,answer,analysis,has_answer,pickable,is_final,opts_bad FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n=== #%s 复核 ==="%qid)
    print("stem:", r["stem"])
    print("answer:", r["answer"])
    print("analysis:", (r["analysis"] or "")[:200])
con.close()
