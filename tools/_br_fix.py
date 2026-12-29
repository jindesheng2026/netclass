# -*- coding: utf-8 -*-
"""D223 B 类：补回题干开头卷源括注的右括号（15 条）

只补括号，不改任何题干内容：
 1) 11 条「（…联考/练习/月考/内江市/山东淄博」缺右括号 → 在卷源括注末尾补「）」
 2) 4 条用了半角「)」→ 统一成全角「）」
"""
import os, json, time, sqlite3
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in os.sys.argv

# (qid, 原文片段, 替换后片段)
FIX = [
    (94031,   "（2020·山西省八校高三上学期第一次联考如图所示", "（2020·山西省八校高三上学期第一次联考）如图所示"),
    (543392,  "（2020·山西省八校高三上学期第一次联考如图所示", "（2020·山西省八校高三上学期第一次联考）如图所示"),
    (1010184, "（23-24七年级·江苏连云港·阶段练习计算：", "（23-24七年级·江苏连云港·阶段练习）计算："),
    (1213889, "（23-24七年级·江苏连云港·阶段练习计算：", "（23-24七年级·江苏连云港·阶段练习）计算："),
    (1472626, "（23-24七年级·江苏连云港·阶段练习计算：", "（23-24七年级·江苏连云港·阶段练习）计算："),
    (1561858, "（2020·江苏省海头高级中学高一月考", "（2020·江苏省海头高级中学高一月考）"),
    (1604678, "（2011.内江市液化石油气", "（2011.内江市）液化石油气"),
    (1605362, "（2011.内江市“低碳生活”", "（2011.内江市）“低碳生活”"),
    (1889899, "（2024·山东淄博", "（2024·山东淄博）"),
    # 半角→全角
    (542069,  "（2022广东潮州二模)", "（2022广东潮州二模）"),
    (1574087, "（2012•德州)", "（2012•德州）"),
    (1611846, "（2011哈尔滨)", "（2011哈尔滨）"),
    (2085770, "（2009·锦州学业考)", "（2009·锦州学业考）"),
]

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
chg, miss = [], []
for qid, old, new in FIX:
    q = c.execute("SELECT id, resource_id, seq, stem FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        miss.append((qid, "题目不存在")); continue
    st = q["stem"] or ""
    if new in st:
        miss.append((qid, "已是目标形态")); continue
    if st.count(old) != 1:
        miss.append((qid, "锚点命中 %d 次：%s" % (st.count(old), old[:20]))); continue
    chg.append({"id": qid, "rid": q["resource_id"], "seq": q["seq"], "old": old, "new": new,
                "stem_before": st})
print("可改 %d 条，跳过 %d 条" % (len(chg), len(miss)))
for m in miss:
    print("  跳过", m)
for x in chg:
    print("  #%s rid=%s %s" % (x["id"], x["rid"], x["new"][:46]))
if not WRITE:
    print("（dry run）"); raise SystemExit
p = r"data/backup/题干括注补右括号_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump(chg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in chg:
    st = x["stem_before"].replace(x["old"], x["new"], 1)
    c.execute("UPDATE questions SET stem=? WHERE id=?", (st, x["id"]))
c.commit()
print("落库 %d 条 -> %s" % (len(chg), p))
