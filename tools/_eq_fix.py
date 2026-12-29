# -*- coding: utf-8 -*-
"""D230：A 类「公式整段切图」182 题处置
1) #1152301 已据源 PDF 第3页第12题人工读图确证，重写题干；
2) 其余按「只隔离不猜内容」标 txt_bad=1 / txt_reason='公式整段切图' / pickable=0。
"""
import json, os, sqlite3, datetime
os.chdir(r"E:\jin\netclass")

A = json.load(open(r"data\_eqempty_scan.json", encoding="utf-8"))["A"]
ids = [x["qid"] for x in A]
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

old = c.execute(
    "SELECT id, pickable, txt_bad, txt_reason, stem FROM questions WHERE id IN (%s)"
    % ",".join(str(i) for i in ids)).fetchall()
bak = [dict(r) for r in old]
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
path = r"data\backup\公式整段切图_隔离_%s.json" % ts
json.dump(bak, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份 %d 题 → %s" % (len(bak), path))
print("隔离前：pickable=1 共 %d 题，已 txt_bad 共 %d 题"
      % (sum(1 for r in bak if r["pickable"] == 1), sum(1 for r in bak if r["txt_bad"] == 1)))

# 1) 单条实证重建
NEW_STEM = "计算：2020⁰+（−1/2）⁻¹＝　．"
c.execute("UPDATE questions SET stem=? WHERE id=1152301", (NEW_STEM,))
print("重写 #1152301 →", NEW_STEM)

# 2) 其余隔离
rest = [i for i in ids if i != 1152301]
for i in rest:
    c.execute("""UPDATE questions SET txt_bad=1, txt_reason='公式整段切图', pickable=0
                 WHERE id=?""", (i,))
c.commit()
print("隔离 %d 题" % len(rest))

n_tb = c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0]
n_pk0 = c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0]
n_bad_pk1 = c.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1 AND pickable=1").fetchone()[0]
print("全库 txt_bad=1 → %d；pickable=0 → %d；txt_bad&pickable=1 → %d" % (n_tb, n_pk0, n_bad_pk1))
q = c.execute("SELECT stem, answer, txt_bad, txt_reason, pickable FROM questions WHERE id=1152301").fetchone()
print("复核 #1152301:", dict(q))
