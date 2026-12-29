import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
NEW={
2149265:dict(
 stem="如图，某校园的学子餐厅 Wi-Fi 密码做成了数学题，小亮在餐厅就餐时，思索了会，输入密码，顺利的连接到了学子餐厅的网络．若他输入的密码是 2842■，最后两位被隐藏了，那么被隐藏的两位数是____．\n（图中账号为 Xue Zi Can Ting，并列出 5⊕3⊕2=151025，9⊕2⊕4=183654，8⊕6⊕3=482472，7⊕2⊕5=143549）\n【IMG:p743361_p2_1.png】",
 answer="70",
 analysis="本题考查了数字类规律探索、单项式乘多项式的应用，正确发现规律是解题关键．\n观察已知等式：5⊕3⊕2=151025，9⊕2⊕4=183654，8⊕6⊕3=482472，7⊕2⊕5=143549，可知 a⊕b⊕c 的结果依次由 a×b、a×c、a×(b+c) 三段拼接而成，每段均为两位数．\n设等式左边三个数依次为 a、b、c，则密码 2842 的前两位 28 = a×b，中间两位 42 = a×c．\n由 28 = 7×4、42 = 7×6 得 a = 7，b = 4，c = 6，\n所以被隐藏的两位数是 a×(b+c) = 7×(4+6) = 70．\n故答案为：70．"),
2123603:dict(
 stem="求下列各式中的 x：\n（1）4x^2-9 = 0\n（2）(1/27)(x-1)^3 = -1",
 answer="（1）x = 3/2，或 x = -3/2；（2）x = -2",
 analysis="（1）根据平方根的定义进行计算即可；\n（2）根据立方根的定义进行计算即可．\n（1）4x^2-9 = 0，x^2 = 9/4，x = ±3/2，∴ x = 3/2，或 x = -3/2；\n（2）(1/27)(x-1)^3 = -1，(x-1)^3 = -27，x-1 = -3，∴ x = -2．\n本题考查了立方根和平方根，掌握平方根和立方根的定义是解题的关键．"),
2150563:dict(
 stem="（23-24 六年级下·上海松江·期末）不等式 (2x-5)/2 ≤ 0 的非负整数解是____．",
 answer="0，1，2",
 analysis="由 (2x-5)/2 ≤ 0 两边同乘 2 得 2x-5 ≤ 0，解得 x ≤ 5/2，\n故该不等式的非负整数解为 0，1，2．"),
1865788:dict(
 stem="若 3-4x^(6-5n) > 2 是一元一次不等式，则 n = ____．",
 analysis="根据一元一次不等式的定义可知 6-5n = 1，从而可求出 n 的值．\n解：∵ 3-4x^(6-5n) > 2 是一元一次不等式，\n∴ 6-5n = 1，\n解得：n = 1．\n故答案为：1．\n本题考查了一元一次不等式的定义，熟练掌握一元一次不等式的特点是解题的关键．"),
}
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    for qid,f in NEW.items():
        conn.execute("drop table if exists _q%d_bak"%qid)
        conn.execute("create table _q%d_bak as select * from questions where id=?"%qid,(qid,))
        sets=",".join("%s=?"%k for k in f)
        conn.execute("update questions set "+sets+" where id=?",tuple(list(f.values())+[qid]))
    conn.commit()
    for qid in NEW:
        r=db.q1("select qtype,stem,options,answer,analysis from questions where id=?",(qid,))
        print("--",qid,r["qtype"],"| ans:",repr(r["answer"])[:70],"| opt:",repr(r["options"])[:30])
        print("   stem:",r["stem"][:80].replace("\n"," / "))
print("done")
