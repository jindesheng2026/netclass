# -*- coding: utf-8 -*-
"""修三题：#1258604 题干/答案、#1780070 解析残缺、#1933220 题干解析尾部混入他题碎片"""
import json, os, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

targets = (1258604, 1780070, 1933220)
old = [dict(q) for q in c.execute(
    "SELECT id, stem, answer, analysis, has_answer, pickable, txt_bad, cond_bad FROM questions WHERE id IN (?,?,?)",
    targets).fetchall()]
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
bp = r"data\backup\用户报3题_%s.json" % ts
json.dump(old, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份 →", bp)

# 1) #1258604：题干分数错位；答案被截成「7」，原文为 4/7
s1 = "若 y/x＝3/7，则（x−y）/x＝　．"
a1 = "4/7"
n1 = ("【分析】根据比例的基本性质变形，设 y＝3k，x＝7k（k≠0），代入所求式子化简即可。"
      "【详解】由 y/x＝3/7 可设 y＝3k，x＝7k，k≠0，"
      "则（x−y）/x＝（7k−3k）/7k＝4k/7k＝4/7。故答案为：4/7。"
      "【点评】本题主要考查了比的基本性质，准确利用性质变形是解题的关键。")
c.execute("UPDATE questions SET stem=?, answer=?, analysis=?, has_answer=1 WHERE id=1258604",
          (s1, a1, n1))

# 2) #1780070：解析只剩【点评】，补分析+解答（面积比 8/18=4/9 → 相似比 2/3）
n2 = ("【分析】由 DE∥BC 可得△ADE∽△ABC，相似三角形的面积比等于相似比的平方，"
      "即 S△ADE∶S△ABC＝（DE/BC）²＝4∶9，结合 S△ADE＝8 即可求出 S△ABC。"
      "【解答】∵在△ABC 中，DE∥BC，∴△ADE∽△ABC，∴S△ADE/S△ABC＝（DE/BC）²＝4/9，"
      "又∵S△ADE＝8，∴S△ABC＝8÷4/9＝18。故答案为 18。"
      "【点评】本题考查了相似三角形的判定与性质，利用了相似三角形面积比等于相似比平方的性质。")
c.execute("UPDATE questions SET analysis=? WHERE id=1780070", (n2,))

# 3) #1933220：题干与解析尾部粘了下一题分式残片「1 3」
q3 = c.execute("SELECT stem, analysis FROM questions WHERE id=1933220").fetchone()
new_stem = q3["stem"].replace("\n1 3", "").replace("1 3", "").rstrip()
new_ana = q3["analysis"].replace("\n1 3", "").replace("1 3", "").rstrip()
c.execute("UPDATE questions SET stem=?, analysis=? WHERE id=1933220", (new_stem, new_ana))
print("  1933220 新题干:", repr(new_stem))
print("  1933220 新解析尾:", repr(new_ana[-40:]))
c.commit()

for qid in targets:
    q = c.execute("SELECT stem, answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    print("\n#%s\n  stem: %s\n  ans: %r\n  ana: %s" % (qid, q["stem"][:110], q["answer"], q["analysis"][:140]))
