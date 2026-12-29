# -*- coding: utf-8 -*-
import sys, csv, os, json
sys.path.insert(0, r"E:\jin\netclass")
import db
OUT = r"E:\jin\netclass\data\export"
rows = []
rows.append(["类别", "题id", "卷id", "病态", "处置", "备份表"])
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    # 本题 #1872964 整卷 5 题出池
    for qid in [1872964, 1872967, 1872968, 1872969, 1872970]:
        r = c.execute("select resource_id from questions where id=?", (qid,)).fetchone()
        rows.append(["A 讲义知识点段当题干", qid, r[0], "题干=讲义知识点段落，answer 串另一题", "出池 pickable=0", "_q187_out_bak"])
    for qid in [1702549, 1703273]:
        rows.append(["B 知识点段混题干（可救）", qid, 733709 if qid == 1702549 else 733731, "stem 前半是「加权平均数」知识点，真题干 703 压在后面", "剥前缀 + analysis 截断(440→262)", "_q187_bak / _q187anl_bak"])
    for qid in [1702555, 1703150]:
        rows.append(["B 知识点段混题干（可救）", qid, 733710 if qid == 1702555 else 733724, "stem 前半是「翻折变换」知识点，真题干 703 压在后面", "剥前缀 + analysis 截断(1475→341)", "_q187_bak / _q187anl_bak"])
    for qid in [1703155, 1703315]:
        rows.append(["B 知识点段混题干 + 答案串题", qid, 733719 if qid == 1703155 else 733733, "stem 前半是「圆周角定理」知识点；answer=π−2（715 蒙古包题串入）", "剥前缀 + 答案/解析按原卷重建", "_q187_bak"])
    for qid in [1318966, 1673987, 1674584, 1675111, 1675113, 1872594, 1872897, 2088451, 2089362, 1702548, 1702551, 1703146, 1703151, 1703153, 1703272, 1703311, 1703313]:
        r = c.execute("select resource_id from questions where id=?", (qid,)).fetchone()
        rows.append(["A 讲义知识点段当题干", qid, r[0] if r else "", "纯知识点段落，无题号/无小问", "出池 pickable=0", "_q187_out_bak"])
rows.append([])
rows.append(["族汇总", "", "", "", "", ""])
rows.append(["族 B 解析尾部吞下一题/下一考点（可截，>=120字）", 556, 304, "analysis 内出现「考点N、」或「N．（20xx/2x-2x」", "截断到锚点前", "_q187anl2_bak"])
rows.append(["族 B 解析尾部吞题（缓冲，截后<120字）", 75, "", "截后只剩题干/半截答案，不截", "仅出清单", "-"])
rows.append(["族 C 「要点诠释」全库规模", 85, 37, "含「要点诠释」的题（池内 25）", "其中 25 条：6 剥前缀救回 / 19 出池；其余 60 条历史已 0", "-"])
p = os.path.join(OUT, "题干混为题目_修复_20261214.csv")
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    for r in rows: w.writerow(r)
print("→", p, len(rows), "行")
