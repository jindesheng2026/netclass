# -*- coding: utf-8 -*-
"""229 条覆盖结果的最终体检 + 交付 CSV"""
import os, csv, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
conn = sqlite3.connect(r"data/app.db")
fix = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正明细.csv", encoding="utf-8-sig")))
st = collections.Counter()
bad = []
rows = []
for x in fix:
    qid, std = int(x["题目id"]), int(x["试卷rid"])
    ans = (conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "")
    unclosed = ans.count("【IMG") - len(IMG.findall(ans))
    missimg = [fn for fn in IMG.findall(ans)
               if not any(os.path.exists(os.path.join("data/media", str(std), os.path.splitext(fn)[0] + e))
                          for e in ALT)]
    if unclosed:
        st["未闭合图标记"] += 1
    if missimg:
        st["图缺"] += len(missimg)
    if not IMG.sub("", ans).strip(" ;；，,。()（）"):
        st["纯图片无文字"] += 1
    if unclosed or missimg:
        bad.append([qid, std, unclosed, len(missimg)])
    rows.append([x["题目id"], x["试卷rid"], x["答案卷rid"], x["seq"], x["判据"],
                 x["原答案"], ans, len(IMG.findall(ans))])
print("229 条体检", dict(st) or "全部通过")
for b in bad[:10]:
    print("  ✗", b)
with open(r"data\export\答案覆盖_残缺修正明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "试卷rid", "答案卷rid", "seq", "判据", "原答案", "覆盖后答案", "答案图数"])
    w.writerows(rows)
print("交付 CSV 已更新", len(rows))
