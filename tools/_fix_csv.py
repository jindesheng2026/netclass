# -*- coding: utf-8 -*-
import sys, csv, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rows = [
 (16724, "数学", "物理", "改标", "题目是滑动变阻器、伏安法测小灯泡电功率（原卷名写数学，实际整卷物理）"),
 (11671, "数学", "物理", "改标", "16724 的副本（dup_of=16724）"),
 (11722, "数学", "物理", "改标", "16724 的副本（dup_of=16724）"),
 (29389, "生物", "物理", "改标", "题目是战车压强、液体压强实验（卷名写生物，实际整卷物理）"),
 (1732, "物理", "化学", "改标", "卷名即化学（盐田区质检_化学），原件 13167 标化学"),
 (1734, "物理", "化学", "改标", "同上 A4 答题卡，原件 13170 标化学"),
 (45598, "数学", "英语", "改标", "第二届英语答案，原件 45522 标英语"),
 (45685, "语文", "数学", "改标", "小学六年级数学试卷参考解答，题目是汉字算式、平均数、整数分组"),
 (20058, "生物", "综合", "改标+出池", "邯郸中考二模理综合卷，物化生混排，单科卷型不适用"),
 (730518, "物理", "综合", "改标+出池", "初二寒假学习规划表，非试卷（76 条全是语文学习计划条目）"),
]
out = r"E:\jin\netclass\data\export\跨科错配_改标结果_20261206.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["资源ID", "资源名", "改前学科", "改后学科", "题数", "处理", "依据"])
    for rid, old, new, act, why in rows:
        r = c.execute("SELECT name, subject, question_count FROM resources WHERE id=?", (rid,)).fetchone()
        w.writerow([rid, r["name"], old, r["subject"], r["question_count"], act, why])
print("已写", out)
print("抽查:", c.execute("SELECT subject, COUNT(*) FROM resources WHERE id IN (16724,11671,11722,29389,1732,1734,45598,45685,20058,730518) GROUP BY 1").fetchall())
