import os, sys, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
fixes = {}

fixes[1285566] = {
 "analysis": ("【分析】本题考查的是实数与数轴，熟知实数与数轴上各点是一一对应关系是解答此题的关键．\n"
   "由题意可知 a<0，b>1，故 a、b 异号，且 |a|<|b|，根据有理数加减法得 a+b 的值应取 b 的符号“+”，故 a+b>0；"
   "由 a<b，利用作差法求得 a−b<0．\n"
   "【详解】解：依题意得：a<0，b>1，\n"
   "∴a、b 异号，且 |a|<|b|．\n"
   "∴A，D 错误，不符合题意；\n"
   "∵a+b>0；\n"
   "∴C 正确，符合题意；\n"
   "∵a−b<0；\n"
   "∴B 错误，不符合题意；\n"
   "故选：C．"),
}

fixes[1963474] = {
 "stem": ("嘉嘉解一元二次方程 2x²−3x=5 的过程如下：\n"
   "解：2x²−3x=5…①\n"
   "a=2，b=3，c=5，…②\n"
   "Δ=b²−4ac=9−4×2×5=−31<0…③\n"
   "方程无实数根．…④\n"
   "（1）嘉嘉解方程的方法是　　　，他的求解过程从第　　　步开始出现错误；\n"
   "（2）请你写出这个方程正确的解题步骤．"),
 "analysis": ("【分析】本题主要考查了一元二次方程的解法，掌握公式法解一元二次方程是关键．\n"
   "（1）根据题意可得解方程的方法是公式法，根据一次项的系数与常数项错误可得答案；\n"
   "（2）先求解 Δ=b²−4ac=(−3)²−4×2×(−5)=49>0，再利用公式法求解即可．\n"
   "【详解】（1）解：嘉嘉解方程的方法是公式法，他的求解过程从第②步开始出现错误；\n"
   "（2）2x²−3x=5，\n"
   "整理得 2x²−3x−5=0，\n"
   "∴a=2，b=−3，c=−5，\n"
   "∴Δ=b²−4ac=(−3)²−4×2×(−5)=49>0，\n"
   "∴方程有两个不相等的实数根，\n"
   "∴x=(−b±√Δ)/(2a)=(3±√49)/(2×2)=(3±7)/4，\n"
   "∴x₁=5/2，x₂=−1．"),
}

bak = []
for qid, kv in fixes.items():
    old = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    bak.append({"id": qid, "stem": old["stem"], "analysis": old["analysis"], "answer": old["answer"]})
    sets = ", ".join("%s=?" % k for k in kv)
    c.execute("UPDATE questions SET %s WHERE id=?" % sets, tuple(kv.values()) + (qid,))
    print("已改 #%s: %s" % (qid, ", ".join(kv.keys())))
c.commit()
p = r"data/backup/用户报2题_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份:", p)
