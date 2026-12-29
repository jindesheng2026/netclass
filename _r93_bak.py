# -*- coding: utf-8 -*-
import sqlite3, sys, json, datetime
sys.path.insert(0, r"E:\jin\netclass")
DB=r"E:\jin\netclass\data\app.db"
TS=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# ---------- 定稿修复内容 ----------
FIX={
1924192:dict(
 stem="（25-26 九年级上·上海·阶段练习）已知：(a)/(2)=(b)/(3)=(c)/(5)．\n(1) 求代数式 (2a+3b−5c)/(a−2b+3c) 的值；\n(2) 当 2a+b+3c=44 时，求 a、b、c 的值．",
 answer="(1) −(12)/(11)；(2) a＝4，b＝6，c＝10",
 analysis="【分析】本题考查了比例的性质．设 (a)/(2)=(b)/(3)=(c)/(5)=k，则 a=2k，b=3k，c=5k，分别代入代数式与方程求解．\n【详解】解：设 (a)/(2)=(b)/(3)=(c)/(5)=k，则 a=2k，b=3k，c=5k．\n(1) 原式=(4k+9k−25k)/(2k−6k+15k)=−(12k)/(11k)=−(12)/(11)；\n(2) 把 a=2k，b=3k，c=5k 代入 2a+b+3c=44，得 4k+3k+15k=44，解得 k=2，∴ a=4，b=6，c=10．"),

1839234:dict(
 stem="定义一种新运算：a⊗b= a−b, (a≥b)；3b, (a<b)，则 3⊗(−1)⊗5 的结果是（）",
 answer="A",
 analysis="【分析】本题考查新定义运算，理解新定义运算的含义是解本题的关键；先根据新定义计算 3⊗(−1)=4，再代入计算 4⊗5 即可．\n【详解】解：∵ a⊗b= a−b (a≥b)，3b (a<b)，\n∴ 3⊗(−1)=3−(−1)=3+1=4，\n∴ 3⊗(−1)⊗5=4⊗5=3×5=15；\n故选 A．"),

2112066:dict(
 stem="当 x＝−(1)/(2) 时，2x²−3x＋x²＋4x−2＝________．",
 answer="−(7)/(4)",
 analysis="【详解】解：原式＝3x²＋x−2．当 x＝−(1)/(2) 时，原式＝3×(1)/(4)−(1)/(2)−2＝(3)/(4)−(2)/(4)−(8)/(4)＝−(7)/(4)．"),

1876826:dict(
 stem="已知 2x+3y−2=0，则 4^(x)×8^(y) 的值为______．",
 answer="4",
 analysis="【分析】本题主要考查幂的乘方与同底数幂的乘法，逆用幂的乘方及同底数幂的乘法法则对所求式子进行整理，再整体代入求值即可．\n【详解】解：4^(x)×8^(y)=2^(2x)×2^(3y)=2^(2x+3y)，\n∵ 2x+3y−2=0，∴ 2x+3y=2，\n∴ 原式=2²=4．\n故答案为 4．"),

2259555:dict(
 stem="若 |a+3|+|b−2|=0，则 ab 的值为________．",
 answer="−6",
 analysis="【详解】解：∵ |a+3|+|b−2|=0，且 |a+3|≥0，|b−2|≥0，∴ a+3=0，b−2=0，∴ a=−3，b=2，∴ ab=(−3)×2=−6．"),

2259493:dict(
 stem="若 |a+3|+|b−2|=0，则 ab 的值为________．",
 answer="−6",
 analysis="【详解】解：∵ |a+3|+|b−2|=0，且 |a+3|≥0，|b−2|≥0，∴ a+3=0，b−2=0，∴ a=−3，b=2，∴ ab=(−3)×2=−6．",
 has_answer=1),

2259571:dict(
 stem="将 (−7)÷(−(3)/(4))÷(−2.5) 转化为乘法运算正确的是（）",
 options=json.dumps(["(−7)×(4)/(3)×(−2.5)","(−7)×(−4)/(3)×(−2.5)","(−7)×(−4)/(3)×(−2)/(5)","(−7)×(−3)/(4)×(−5)/(2)"],ensure_ascii=False),
 answer="C",
 analysis="【详解】解：除以一个不等于 0 的数，等于乘这个数的倒数．\n(−7)÷(−(3)/(4))=(−7)×(−(4)/(3))，(−2.5)=−(5)/(2)，(−7)÷(−(5)/(2))=(−7)×(−(2)/(5))，\n故原式=(−7)×(−(4)/(3))×(−(2)/(5))，故选 C．"),

2147359:dict(
 stem="如果关于 x 的方程 (2m−1)x=2x+1 无解，那么 m 满足的条件是______．",
 answer="m=(3)/(2)",
 analysis="【分析】本题考查一元一次方程的解，根据方程无解得出系数为 0 是解题关键．\n【详解】解：∵关于 x 的方程 (2m−1)x=2x+1 无解，\n∴ 2m−1−2=0，解得 m=(3)/(2)．"),

1869262:dict(
 stem="下列说法：①二元一次方程组的解都是唯一的；②含有两个未知数的方程一定是二元一次方程；③方程 x+y=3 的解有无数个；④解为 x=1，y=−2 的方程组是唯一的；其中正确的是______．",
 answer="③",
 analysis="【分析】根据二元一次方程组解的情况可以判断：二元一次方程的解不都是唯一的，可以是唯一解、无限个解或无解；由二元一次方程的定义判断②；由二元一次方程解的定义判断③．\n【详解】①二元一次方程组的解不都是唯一的，可以是唯一的，也可以是无限个，也可以为无解，∴①不正确；\n②二元一次方程的定义是含有两个未知数，且未知数的指数是 1 的整式方程，②中未知数的指数不一定为 1，∴②不正确；\n③适合一个二元一次方程的每一对未知数的值，叫做这个二元一次方程的一个解，每个二元一次方程都有无数对方程的解，∴③正确；\n④解为 x=1，y=−2 的方程组不是唯一的，有无数个，∴④不正确．\n故答案为③．",
 images="[]"),
}

c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
c.execute("""create table if not exists _r93_bak(
  id integer, field text, old text, new text, ts text)""")

def col(r,k):
    v=r[k]
    return "" if v is None else str(v)

for qid,fix in FIX.items():
    r=c.execute("select * from questions where id=?",(qid,)).fetchone()
    if not r:
        print("NF",qid); continue
    fields=["stem","options","answer","analysis","images"]+(["has_answer"] if "has_answer" in fix else [])
    for f in fields:
        if f not in fix: continue
        old=col(r,f); new=str(fix[f])
        c.execute("insert into _r93_bak(id,field,old,new,ts) values(?,?,?,?,?)",
                  (qid,f,old,new,TS))
        print("="*70)
        print("#%d [%s]"%(qid,f))
        print("OLD:",old[:200].replace("\n"," | "))
        print("NEW:",new[:200].replace("\n"," | "))

c.commit()
print("\nbackup committed, ts=",TS)
