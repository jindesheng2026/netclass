# -*- coding: utf-8 -*-
import sqlite3, os, json, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
def J(x): return json.dumps(x, ensure_ascii=False)

FIX={
2146553:{
 "stem":"三角形 ABC 与三角形 A′B′C′ 在平面直角坐标系中的位置如图所示，三角形 A′B′C′ 是由三角形 ABC 平移得到的。【IMG:p743264_p65_1.png】\n(1) 分别写出点 A′、B′、C′ 的坐标；\n(2) 说明三角形 A′B′C′ 是由三角形 ABC 经过怎样的平移得到的；\n(3) 若点 P(a，b) 是三角形 ABC 内的一点，则平移后三角形 A′B′C′ 内的对应点为 P′，写出点 P′ 的坐标。",
 "answer":"(1) A′(−3，1)，B′(−2，−2)，C′(−1，−1)；(2) 三角形 ABC 先向左平移 4 个单位长度，再向下平移 2 个单位长度，即得到三角形 A′B′C′；(3) P′(a−4，b−2)",
 "analysis":"【分析】本题考查坐标与平移变化，准确识图是解题的关键。\n(1) 根据平面直角坐标系分别写出各点的坐标即可；\n(2) 根据图形，从点 A、A′ 的变化写出平移规律；\n(3) 根据平移规律写出点 P′ 的坐标即可。\n【详解】\n(1) 解：A′(−3，1)，B′(−2，−2)，C′(−1，−1)；\n(2) 解：由点 A(1，3) 到点 A′(−3，1)，横坐标减 4，纵坐标减 2，则向左平移 4 个单位，向下平移 2 个单位得到 △A′B′C′；\n(3) 解：由向左平移 4 个单位，向下平移 2 个单位，得点 P′ 的坐标为 (a−4，b−2)。",
},
1854538:{
 "stem":"如果关于 x 的不等式组 {6x−m≥0①；5x−n<0②} 的整数解仅为 1，2，3，那么适合这个不等式组的整数对 (m，n) 共有（　）",
 "options": ["42对","36对","30对","11对"],
 "answer":"C",
 "analysis":"【分析】本题考查解一元一次不等式组、不等式组的整数解的应用，先求出不等式组的解集，根据已知得出关于 m、n 的不等式组，求出整数解即可，解此题的关键是求出 m、n 的值。\n【详解】解：不等式组 {6x−m≥0①；5x−n<0②}，解①得 x≥m/6，解②得 x<n/5，∴解集为 m/6≤x<n/5；\n∵不等式组的整数解仅为 1，2，3，∴0<m/6≤1，3<n/5≤4；\n∵m、n 为整数，∴m=1、2、3、4、5、6，n=16、17、18、19、20，6×5=30，\n所以适合这个不等式组的整数对 (m,n) 共有 30 对。\n故选：C。",
},
}
for qid,fields in FIX.items():
    row=cur.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not row: print(f"#{qid} 缺"); continue
    for field,new in fields.items():
        old=row[field]
        newv=J(new) if field in ("options","images") else new
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,field,old,newv,ts))
        cur.execute(f"UPDATE questions SET {field}=? WHERE id=?",(newv,qid))
        print(f"#{qid} {field} 已备份并写库")
con.commit()
for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
    print(label,cur.execute(sql).fetchone()[0])
con.close()
