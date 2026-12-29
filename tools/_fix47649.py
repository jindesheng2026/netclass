# -*- coding: utf-8 -*-
"""卷 47649 补 6 道丢题（原卷 3/4/7/10/20/34），并按原卷题号重排 seq

依据：Word COM 抽出的原文（data\\export\\卷47649_原文.txt），原卷 35 题，库内 29 题。
丢题实测 6 道，比用户口径的 5 道多一道原卷第 20 题（判断题「6□000≈6万」）。
另：库内 seq=32 题干尾部混入了原卷第 34 题的题干（原 34 的答案整段丢失）。
"""
import os, sys, json, sqlite3, time, shutil
os.chdir(r"E:\jin\netclass")
DB = r"data/app.db"
RID = 47649

NEW = [
    # (原题号, qtype, 题干, options, 答案)
    (3, "choice", "小明画了一条（　　）长20cm．", ["直线", "射线", "线段"],
     "解：由分析可知：小明画了一条线段长20cm．故选：C．"),
    (4, "choice", "如图中，互相垂直的直线一共有（　　）组．", ["4", "3", "2"],
     "解：如图中，互相垂直的直线一共有3组．故选：B．"),
    (7, "choice", "由一副三角尺可以拼成的角是（　　）", ["100°", "90°", "75°"],
     "解：60+30＝90（度），30+45＝75（度），所以由一副三角尺可以拼成的角是90°和75°，"
     "由一副三角板中四种角的度数拼不成100°的角．故选：BC．"),
    (10, "choice", "应用乘法运算定律把3.8×9.99改写成（　　）可以使计算简便．",
     ["3.8×10﹣3.8×0.1", "3.8×10﹣0.01", "3.8×10﹣3.8×0.01"],
     "解：3.8×9.99＝3.8×（10﹣0.01）＝3.8×10﹣3.8×0.01＝38﹣0.038＝37.962 故选：C．"),
    (20, "judge", "6□000≈6万，□里可以填的数字有5个．　（判断对错）", "[]",
     "解：6□000≈6万，□里可以填1～4，共4个数字．原题说法错误．故答案为：×．"),
    (34, "solve", "小明收藏了46本童话故事书，小军收藏的童话故事书比小明的2倍多一些，"
     "小丽收藏的童话故事书比小明的3倍少一些．小军最少收藏了多少本？小丽最多收藏了多少本？", "[]",
     "解：（1）46×2+1＝92+1＝93（本）答：小军最少收藏了93本．"
     "（2）46×3﹣1＝138﹣1＝137（本）答：小丽最多收藏了137本．"),
]

TRAIL = ("小明收藏了46本童话故事书，小军收藏的童话故事书比小明的2倍多一些，"
         "小丽收藏的童话故事书比小明的3倍少一些．小军最少收藏了多少本？小丽最多收藏了多少本？")

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = list(c.execute("SELECT id, seq, qtype, stem, answer, has_answer, pickable FROM questions WHERE resource_id=? ORDER BY seq", (RID,)))
print("改前 %d 题，seq %s..%s" % (len(rows), rows[0]["seq"], rows[-1]["seq"]))

bak = {"rid": RID, "time": time.strftime("%Y%m%d_%H%M%S"),
       "old": [{"id": r["id"], "seq": r["seq"], "stem": r["stem"], "answer": r["answer"],
                "has_answer": r["has_answer"], "pickable": r["pickable"]} for r in rows]}
os.makedirs(r"data/backup", exist_ok=True)
bp = r"data/backup/卷47649_补题与重排_%s.json" % bak["time"]
shutil.copy2(DB, r"data/backup/app.db_卷47649_%s.bak" % bak["time"])
json.dump(bak, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份 ->", bp)

# 1) 原卷题号映射：库 seq>=20 且 <=32 → +1（判断/解答段整体前移了一步）；33 → 35
for r in rows:
    old = r["seq"]
    new = old + 1 if 20 <= old <= 32 else (35 if old == 33 else old)
    c.execute("UPDATE questions SET seq=?, src_seq=? WHERE id=?", (new, new, r["id"]))

# 2) 去掉 seq=32（现改 33）题干尾部混入的原第 34 题
for r in rows:
    if r["seq"] == 32:
        st = r["stem"] or ""
        if TRAIL in st:
            cut = st.split(TRAIL)[0].rstrip()
            c.execute("UPDATE questions SET stem=? WHERE id=?", (cut, r["id"]))
            print("清洗混入题干：id=%s 原长 %d -> %d" % (r["id"], len(st), len(cut)))
        else:
            print("!! 未找到混入尾部，跳过：id=%s" % r["id"])

# 3) 插入 6 道题
for seq, qt, stem, opts, ans in NEW:
    c.execute(
        "INSERT INTO questions(resource_id, seq, qtype, stem, options, answer, analysis, points, score,"
        " difficulty, images, has_answer, pickable, src_seq) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (RID, seq, qt, stem, json.dumps(opts, ensure_ascii=False), ans, "", "[]", 2.0, "中", "[]",
         1, 1, seq))
c.commit()

# 4) 复核
print("-" * 70)
n = 0
for q in c.execute("SELECT id, seq, qtype, stem, answer FROM questions WHERE resource_id=? ORDER BY seq", (RID,)):
    n += 1
    print("seq=%-2s %-6s %s%s" % (q["seq"], q["qtype"], (q["stem"] or "")[:52].replace("\n", " "),
                                  "" if q["answer"] else "   <<无答案"))
print("改后 %d 题" % n)
c.execute("UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?), "
          "answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND COALESCE(answer,'')<>'') "
          "WHERE id=?", (RID, RID, RID))
c.commit()
r = c.execute("SELECT question_count, answer_count FROM resources WHERE id=?", (RID,)).fetchone()
print("resources 计数 -> 题 %s / 有答案 %s" % (r["question_count"], r["answer_count"]))
