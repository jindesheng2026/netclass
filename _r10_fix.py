import sys, json; sys.path.insert(0,r"E:\jin\netclass")
import db
stem=("如图，已知 AB∥CD，BE 平分∠ABC，DE 平分∠ADC，∠BAD＝70°，∠BCD＝40°，则∠BED 的度数为______．\n"
      "【IMG:p739843_p20_3.png】")
ana=("先根据角平分线的定义，得出 ∠ABE＝∠CBE＝1/2∠ABC，∠ADE＝∠CDE＝1/2∠ADC，再根据三角形内角和定理，推理得出 ∠BAD+∠BCD＝2∠E，进而求得 ∠E 的度数．\n"
 "解：∵BE 平分∠ABC，DE 平分∠ADC，\n"
 "∴∠ABE＝∠CBE＝1/2∠ABC，∠ADE＝∠CDE＝1/2∠ADC，\n"
 "∵∠ABE+∠BAD＝∠E+∠ADE，∠BCD+∠CDE＝∠E+∠CBE，\n"
 "∴∠ABE+∠BAD+∠BCD+∠CDE＝∠E+∠ADE+∠E+∠CBE，\n"
 "∴∠BAD+∠BCD＝2∠E，\n"
 "∵∠BAD＝70°，∠BCD＝40°，\n"
 "∴∠E＝1/2(∠BAD+∠BCD)＝1/2(70°+40°)＝55°．\n"
 "故答案为：55°．\n"
 "【点评】此题考查了平行线的性质，三角形内角和定理，对顶角相等的性质，熟练掌握性质和定理是解题的关键．")
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _q2129761_bak")
    conn.execute("create table _q2129761_bak as select id,stem,options,answer,analysis,images from questions where id=2129761")
    conn.execute("UPDATE questions SET stem=?,answer=?,analysis=?,images=? WHERE id=2129761",
        (stem,"55°",ana,json.dumps(["p739843_p20_3.png"],ensure_ascii=False)))
    conn.commit()
    r=conn.execute("select stem,answer,analysis,images from questions where id=2129761").fetchone()
    print("stem 图:",r[0].count("【IMG:"),"ans:",r[1],"ana 图:",r[2].count("【IMG:"),"images:",r[3])
    n=conn.execute("select count(*) from questions where pickable=1 and answer like '%【IMG:%'").fetchone()[0]
    print("全库 answer 含 IMG 的题:",n)
