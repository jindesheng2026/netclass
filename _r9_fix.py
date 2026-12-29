import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
P={}
# 1
P[2127765]=dict(
 stem="按一定规律排列的数依次为：-a/2，a^3/3，-a^5/4，a^7/5，…，其中a≠0，按此规律排列下去，第10 个数是______．",
 answer="a^19/11",
 analysis=("本题考查与单项式有关的规律探究，观察指数规律与符号规律，进行解答便可．\n"
 "解：观察可得：\n第 1 个数为 -a/2，第 2 个数为 a^3/3，第 3 个数为 -a^5/4，第 4 个数为 a^7/5，…\n"
 "∴ 第 n 个数的分母为 n+1，指数的规律为 2n-1，系数的符号规律为 (-1)^n，\n"
 "∴ 第 n 个数为 (-1)^n·a^(2n-1)/(n+1)，\n"
 "当 n=10 时，(-1)^10·a^19/11 = a^19/11．\n故答案为：a^19/11．"))
# 2
P[2096843]=dict(
 stem=("已知整式 -5x^2y^(m+1) + xy^2 - 3x^3 - 6 是关于 x、y 的六次四项式，且单项式 3x^(2n)y^(5-m) 的次数与该整式的次数相同．\n"
 "(1)求 m、n 的值；\n(2)请将该多项式按 x 的降幂重新排列．"),
 answer="(1)m = 3，n = 2；(2)-3x^3-5x^2y^4 + xy^2 - 6",
 analysis=("本题考查了多项式及单项式的相关概念，几个单项式的和（或者差）叫做多项式，多项式中的每个单项式叫做多项式的项，这些单项式中的最高项次数，就是这个多项式的次数．\n"
 "（1）根据题意得出 2+m+1=6，2n+5-m=6，求出 m、n 的值即可；\n"
 "（2）由（1）得出原多项式为 -5x^2y^4 + xy^2 - 3x^3 - 6，再重新排列即可得到答案．\n"
 "（1）解：∵多项式 -5x^2y^(m+1) + xy^2 - 3x^3 - 6 是关于 x、y 的六次四项式，且单项式 3x^(2n)y^(5-m) 的次数与该多项式的次数相同，\n"
 "∴ 2+m+1=6，2n+5-m=6，\n解得：m = 3，n = 2；\n"
 "（2）解：∵m = 3，∴原多项式为 -5x^2y^4 + xy^2 - 3x^3 - 6，\n"
 "∴将该多项式按 x 的降幂重新排列为：-3x^3 -5x^2y^4 + xy^2 -6．"))
# 3
P[2105850]=dict(
 stem="已知 x=2a，y=b 是二元一次方程 2x-5y+7=0 的一个解，则代数式 9-8a+10b 的值为 _______．",
 answer="23．",
 analysis=("把 x=2a，y=b 代入方程得 4a-5b=-7，再根据 9-8a+10b=9-2(4a-5b)，进行整体代入求解即可．\n"
 "【解答】解：∵ x=2a，y=b 是二元一次方程 2x-5y+7=0 的一个解，把 x=2a，y=b 代入得 4a-5b+7=0，即 4a-5b=-7，\n"
 "∴ 9-8a+10b=9-2(4a-5b)=9-2×(-7)=23，故答案为：23．"))
# 4
P[1871676]=dict(
 stem="定义新运算：对于任意实数 a，b 都有 a⊕b=a(a-b)+1，其中等式右边是通常的加法、减法及乘法运算．如 2⊕5=2×(2-5)+1=2×(-3)+1=-5，那么不等式 3⊕x<13 的解集为（　）",
 answer="A",
 analysis=("本题考查了一元一次不等式的解法，正确理解新定义是解题的关键．根据新定义得到 3(3-x)+1<13，再解不等式即可．\n"
 "解：由题意，得：3⊕x = 3(3-x)+1<13，\n解得：x > -1，\n故选：A．"))
# 5
P[1880165]=dict(
 stem="下列方程组中，① 2x-y=1，y=z+1；② x=0，y=3；③ x-y=0，2x+3y=5；④ x^2+y=1，x+2y=-1，属于二元一次方程组的有（　）",
 options=json.dumps(["1 个","2 个","3 个","4 个"],ensure_ascii=False),
 answer="B",
 analysis=("本题考查了二元一次方程组的定义，满足三个条件：①共含有两个未知数；②未知数的最高次数为 1 次；③整式方程．据此进行逐个分析，即可作答．\n"
 "解：① 2x-y=1，y=z+1 含有三个未知数，故①不属于二元一次方程组；\n"
 "② x=0 与 y=3 满足二元一次方程组的定义，故②属于二元一次方程组；\n"
 "③ x-y=0 与 2x+3y=5 满足二元一次方程组的定义，故③属于二元一次方程组；\n"
 "④ x^2+y=1 与 x+2y=-1 的未知数的最高次数是 2，故④不属于二元一次方程组；\n故选：B．"))
# 6
P[1852539]=dict(
 options=json.dumps(["如果 a+c = b+c，那么 a = b","如果 a = b，那么 a+c = b+c","如果 2a = 2b，那么 a = b","如果 a = b，那么 2a = 2b"],ensure_ascii=False),
 answer="A",
 analysis=("本题考查等式的基本性质：等式两边同时加上或减去同一个数（式），等式仍成立．\n"
 "解：由天平第一次称量可知，左盘放一个“□”和一个“△”，右盘放一个“○”和一个“△”时天平平衡，即 a+c = b+c；\n"
 "第二次称量时，两边同时去掉一个“△”，左盘只剩“□”，右盘只剩“○”，天平仍平衡，即 a = b．\n"
 "整个过程是等式两边同时减去 c，对应变形“如果 a+c=b+c，那么 a=b”．\n故选：A．"))
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _r9_bak")
    conn.execute("create table _r9_bak as select id,stem,options,answer,analysis from questions where id in (%s)"%",".join(str(k) for k in P))
    for qid,d in P.items():
        sets=[]; args=[]
        for k,v in d.items(): sets.append("%s=?"%k); args.append(v)
        conn.execute("UPDATE questions SET %s WHERE id=?"%",".join(sets), tuple(args)+ (qid,))
    conn.commit()
    for qid in P:
        r=conn.execute("select stem,options,answer,analysis from questions where id=?",(qid,)).fetchone()
        print(qid,"stem%d opts%d ans%d ana%d"%(len(r[0] or ""),len(r[1] or ""),len(r[2] or ""),len(r[3] or "")))
    print("备份 _r9_bak:",conn.execute("select count(*) from _r9_bak").fetchone()[0])
