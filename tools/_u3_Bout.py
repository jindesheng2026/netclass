# -*- coding: utf-8 -*-
"""导出 B 类 33 条处置清单"""
import csv, json, os, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
hits = json.load(open(r"data\_u3_B.json", encoding="utf-8"))
FIX = {1165223: "1/2x(x-1)=45", 1172023: "4√2-2", 1176094: "2/3", 1205916: "6-3√3",
       1155636: "1/2", 1172173: "1/2", 1172195: "1/2", 1259426: "1/2", 1173331: "1/2",
       1175460: "1/2", 1175482: "1/2", 1896012: "1/6"}
p = r"data\export\分数答案截断_处置清单.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题ID", "卷ID", "原答案", "解析里的分数", "状态", "新答案"])
    for h in hits:
        q = c.execute("SELECT answer, stem FROM questions WHERE id=?", (h["qid"],)).fetchone()
        st = "已修" if h["qid"] in FIX else "未动（误判：根号/比例/串题）"
        w.writerow([h["qid"], h["rid"], h["ans"], h["frac"], st, FIX.get(h["qid"], "")])
print("写出 %d 行 → %s（已修 %d，未动 %d）" % (len(hits), p, len(FIX), len(hits) - len(FIX)))
