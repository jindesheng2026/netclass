# -*- coding: utf-8 -*-
import sqlite3, sys, io, json, datetime
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

plan={
 1887538:{
   "options":["-2","0","1","2"],
 },
 1928054:{
   "stem":"（23-24 九年级上·河北石家庄·期中）如图，△ABC 与 △DEF 是位似图形，位似中心为 O，OA:AD=1:2，下列结论正确的有（）\n① △ABC 与 △DEF 的相似比为 (1)/(3)；② (AC)/(DF)=(1)/(2)；③ (△OBC 的周长)/(△OEF 的周长)=(1)/(3)；④ (S△ABC)/(S△DEF)=(1)/(4)．\n【IMG:p736797_p19_1.png】",
   "answer":"B",
   "analysis":"【分析】本题考查位似图形的性质、相似多边形的性质，根据位似图形的性质、相似多边形的性质判断即可；掌握位似图形的性质是解题关键．\n【详解】解：∵ OA:AD=1:2，\n∴ OA:OD=1:3，\n∵ △ABC 与 △DEF 是位似图形，位似中心为 O，\n∴ △ABC ∽ △DEF．\n∴ △ABC 与 △DEF 的相似比为 (1)/(3)，(AC)/(DF)=(1)/(3)，故①正确，②错误；\n∴ (△OBC 的周长)/(△OEF 的周长)=(AC)/(DF)=(1)/(3)，(S△ABC)/(S△DEF)=((1)/(3))²=(1)/(9)，故③正确，④错误．\n故正确的个数是 2 个，\n故选：B．",
   "images":"[\"p736797_p19_1.png\"]",
 },
 1893279:{
   "stem":"（2024·山东烟台·中考真题）已知二次函数 y=ax²+bx+c 的 y 与 x 的部分对应值如下表：\nx：−4，−3，−1，1，5\ny：0，5，9，5，−27\n下列结论：① abc>0；②关于 x 的一元二次方程 ax²+bx+c=9 有两个相等的实数根；③当 −4<x<1 时，y 的取值范围为 0<y<5；④若点 (m,y₁)，(−m−2,y₂) 均在二次函数图象上，则 y₁=y₂；⑤满足 ax²+(b+1)x+c<2 的 x 的取值范围是 x<−2 或 x>3．其中正确结论的序号为 ．",
   "answer":"①②④",
   "analysis":"【分析】本题考查了二次函数的图象和性质，利用待定系数法求出 a、b、c 的值即可判断①；利用根的判别式即可判断②；利用二次函数的性质可判断③；利用对称性可判断④；画出函数图形可判断⑤；掌握二次函数的图象和性质是解题的关键．\n【详解】解：把 (−4,0)，(−1,9)，(1,5) 代入 y=ax²+bx+c 得，\n16a−4b+c=0；a−b+c=9；a+b+c=5，\n解得 a=−1，b=−2，c=8．\n∴ abc>0，故①正确；\n∵ a=−1，b=−2，c=8，\n∴ y=−x²−2x+8．\n当 y=9 时，−x²−2x+8=9，\n∴ x²+2x+1=0，\n∵ Δ=2²−4×1×1=0，\n∴关于 x 的一元二次方程 ax²+bx+c=9 有两个相等的实数根，故②正确；\n∵抛物线的对称轴为直线 x=(−3+1)/(2)=−1，\n∴抛物线的顶点坐标为 (−1,9)，\n又∵ a<0，\n∴当 x<−1 时，y 随 x 的增大而增大，当 x>−1 时，y 随 x 的增大而减小，当 x=−1 时，函数取最大值 9，\n∵ x=−3 与 x=1 时函数值相等，等于 5，\n∴当 −4<x<1 时，y 的取值范围为 0<y≤9，故③错误；\n∵ (m+(−m−2))/(2)=−1，\n∴点 (m,y₁)，(−m−2,y₂) 关于对称轴 x=−1 对称，\n∴ y₁=y₂，故④正确；\n由 ax²+(b+1)x+c<2 得 ax²+bx+c<−x+2，\n即 −x²−2x+8<−x+2，\n画函数 y=−x²−2x+8 和 y=−x+2 图象如下：\n【IMG:p734505_p33_1.png】\n由 y=−x+2，y=−x²−2x+8 解得 x₁=2，y₁=0；x₂=−3，y₂=5，\n∴ A(2,0)，B(−3,5)，\n由图形可得，当 x<−3 或 x>2 时，−x²−2x+8<−x+2，即 ax²+(b+1)x+c<2，故⑤错误；\n综上，正确的结论为①②④，\n故答案为：①②④．",
 },
 1896569:{
   "stem":"如图，在△ABC 中，AB=AC，AD⊥BC，垂足为点 D．设 AB⃗=a⃗，BC⃗=b⃗，那么 AD⃗=____（结果用 a⃗、b⃗ 的式子表示）．\n【IMG:p734627_x3_3_54.png】",
   "answer":"a⃗+(1)/(2)b⃗",
   "analysis":"【详解】解：∵在△ABC 中，AB=AC，AD⊥BC，垂足为点 D．\n∴ BD=(1)/(2)BC，\n∵ AB⃗=a⃗，BC⃗=b⃗，\n∴ AD⃗=a⃗+(1)/(2)b⃗，\n故答案为：a⃗+(1)/(2)b⃗．",
 },
}

cur.execute("""CREATE TABLE IF NOT EXISTS _r90_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

def norm(v):
    if isinstance(v, list): return json.dumps(v, ensure_ascii=False)
    return v

for qid, fields in plan.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not row: print("NOT FOUND",qid); continue
    for fld, new in fields.items():
        old=row[fld]
        cur.execute("INSERT INTO _r90_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                    (qid,fld,old,norm(new),ts))
        cur.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(norm(new),qid))
        print(f"#{qid} {fld} 备份回填")
con.commit()

for qid in plan:
    r=cur.execute("SELECT id,stem,answer,analysis,options,images FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n=== #%s ==="%qid)
    print("stem:", r["stem"])
    print("options:", r["options"])
    print("answer:", r["answer"])
    print("images:", r["images"])
    print("analysis:", (r["analysis"] or "")[:160])
con.close()
