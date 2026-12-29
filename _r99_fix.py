# -*- coding: utf-8 -*-
import sqlite3, os, json, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def J(x): return json.dumps(x, ensure_ascii=False)

# 每条: id -> {field: newval}; field 取 stem/options/answer/analysis/qtype/images
FIX={
1843835:{
 "options": ["若 a=b，则 ac=bc","若 a/c=b/c，则 a=b","若 a=b，则 a/c=b/c","若 a=b，则 a/(c²+1)=b/(c²+1)"],
 "answer":"C",
 "analysis":"【分析】根据等式的性质逐项判断即可。\n【详解】A．若 a=b，两边同乘 c，得 ac=bc，变形正确，不符合题意；\nB．若 a/c=b/c，由分式有意义知 c≠0，两边同乘 c，得 a=b，变形正确，不符合题意；\nC．若 a=b，两边除以 c 时未保证 c≠0，当 c=0 时无意义，变形不正确，符合题意；\nD．因为 c²+1≥1>0，两边同除以 c²+1，得 a/(c²+1)=b/(c²+1)，变形正确，不符合题意。\n故选：C。",
},
2152776:{
 "stem":"在同一个问题中，分别用正数与负数表示的量具有______的意义。",
 "answer":"相反",
},
1872063:{
 "stem":"如图，在△ABC 中，AB 边上的高线是（） 【IMG:p732644_p5_4.png】",
},
1842114:{
 "stem":"在 −3x=2，0，5y−1，S=πd²/4，x≥y，s/t，a²⁰⁰⁶ 中，是代数式的有（　）个．",
 "options": ["4","5","6","7"],
 "answer":"A",
 "analysis":"【分析】根据代数式的定义对各小题进行分析即可求出答案。\n【详解】−3x=2，S=πd²/4 是等式，x≥y 是不等式；则代数式有 0，5y−1，s/t，a²⁰⁰⁶，故代数式共有 4 个。\n故选：A。\n【点睛】此题考查了代数式的概念，熟练掌握代数式的概念是解答此题的关键。",
 "images": [],
},
1846369:{
 "stem":"多项式 −9x²y + 36xy² − 3xy 提公因式 −3xy 后的另一个因式为______．",
 "answer":"3x−12y+1",
 "analysis":"本题主要考查了提公因式法因式分解，熟练掌握提公因式法的常用方法是解题关键。根据提公因式法分解因式进而即可求解。\n解：−9x²y + 36xy² − 3xy = −3xy(3x − 12y + 1)，\n所以，多项式 −9x²y + 36xy² − 3xy 提公因式 −3xy 后的另一个因式为 3x − 12y + 1。\n故答案为：3x−12y+1．",
},
1842510:{
 "stem":"若(m+1)x^{|2m+3|}=6 是关于 x 的一元一次方程，则 m 的值为______．",
 "answer":"−2",
 "analysis":"本题考查一元一次方程的定义。\n解：根据一元一次方程的定义，x 的次数为 1 且一次项系数不为 0：\n|2m+3|=1，解得 2m+3=1 或 2m+3=−1，即 m=−1 或 m=−2；\n又 m+1≠0，即 m≠−1，故 m=−2。",
},
1843512:{
 "stem":"若(m+1)x^{|2m+3|}=6 是关于 x 的一元一次方程，则 m 的值为______．",
 "answer":"−2",
 "analysis":"本题考查一元一次方程的定义。\n解：根据一元一次方程的定义，x 的次数为 1 且一次项系数不为 0：\n|2m+3|=1，解得 2m+3=1 或 2m+3=−1，即 m=−1 或 m=−2；\n又 m+1≠0，即 m≠−1，故 m=−2。",
},
2105465:{
 "qtype":"choice",
 "stem":"下列分数中，能化为有限小数的是（　）",
 "options": ["1/12","3/12","1/15","5/15"],
 "answer":"B",
 "analysis":"【分析】本题考查分数和小数的互化，解题的关键是运用有理数的除法法则分别计算即可判断。\n【详解】A．1/12 不能化为有限小数，故此选项不符合题意；\nB．3/12 = 1/4 = 0.25，能化为有限小数，故此选项符合题意；\nC．1/15 不能化为有限小数，故此选项不符合题意；\nD．5/15 = 1/3，不能化为有限小数，故此选项不符合题意。\n故选：B。",
 "images": [],
},
}

def norm(field,val):
    if field=="options" and isinstance(val,list): return J(val)
    if field=="images" and isinstance(val,list): return J(val)
    return val

for qid,fields in FIX.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not row:
        print(f"#{qid} 缺题，跳过"); continue
    for field,new in fields.items():
        old=row[field]
        newv=norm(field,new)
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                    (qid,field,old,newv,ts))
        cur.execute(f"UPDATE questions SET {field}=? WHERE id=?",(newv,qid))
        print(f"#{qid} {field}: 备份旧值 -> 已写新值")
con.commit()

# 复核库量
for label,sql in [("total","SELECT COUNT(*) FROM questions"),
                  ("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),
                  ("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
    print(label, cur.execute(sql).fetchone()[0])
con.close()
print("done",ts)
