import os, sys, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")

fixes = {}

# ---- #1942494 选项根号丢失 ----
fixes[1942494] = {
    "options": json.dumps(["√((-2)²) = -2", "√49 = ±7", "√((-4)²) = ±4", "-√((-3)²) = -3"], ensure_ascii=False),
    "analysis": ("本题考查了算术平方根，二次根式的性质化简，据此相关性质内容进行分析计算，即可作答．\n"
                 "解：A、√((-2)²) = 2 ≠ -2，故该选项不符合题意；\n"
                 "B、√49 = 7 ≠ ±7，故该选项不符合题意；\n"
                 "C、√((-4)²) = 4 ≠ ±4，故该选项不符合题意；\n"
                 "D、-√((-3)²) = -3，故该选项符合题意；\n"
                 "故选：D．"),
}

# ---- #1963576 题干表格竖线化 ----
fixes[1963576] = {
    "stem": ("现有甲、乙两种糖果的价格与质量如下表：\n"
             "种类 | 甲 | 乙\n"
             "价格/（元/kg） | 30 | 20\n"
             "质量/kg | 2 | 3\n"
             "将上表中的甲、乙两种糖果混合成什锦糖果．若商家用加权平均数来确定什锦糖果的价格，"
             "则这 5kg 什锦糖果的价格为 　元/kg．"),
}

# ---- #1949706 题干分式残缺 + 答案误抓题干 + 解析重复/乱码 ----
fixes[1949706] = {
    "stem": ("（本题 6 分）已知关于 x 的方程 (m²−m)x²−4mx+4 = 0 有两个不相等的实数根．\n"
             "(1)求 m 的取值范围；\n"
             "(2)若 m 为整数，且 m < 3，a 是方程的一个根，"
             "求代数式 2a²−2a−(3a²−1)/2+1 的值．"),
    "answer": "(1)m>0 且 m≠1\n(2)1/2",
    "analysis": ("【详解】（1）解：由题意得 m²−m ≠ 0，\n"
                 "∴ m ≠ 0，m ≠ 1，\n"
                 "Δ = (−4m)² − 4(m²−m)×4 = 16m > 0，\n"
                 "∴ m > 0，\n"
                 "∴ m > 0 且 m ≠ 1．……（3 分）\n"
                 "（2）解：由题意得 0 < m < 3，且 m ≠ 1 的整数，\n"
                 "∴ m = 2．\n"
                 "将 x = a，m = 2 代入 (m²−m)x²−4mx+4 = 0，\n"
                 "得 a²−4a = −2．\n"
                 "2a²−2a−(3a²−1)/2+1\n"
                 "= 2a²−2a−(3a²)/2+1/2+1\n"
                 "= 1/2 a²−2a+3/2\n"
                 "= 1/2 (a²−4a)+3/2，\n"
                 "将 a²−4a = −2 代入 1/2(a²−4a)+3/2 中，\n"
                 "= 1/2×(−2)+3/2 = 1/2．……（6 分）"),
}

cols = ("stem", "options", "answer", "analysis")
bak = {"ts": datetime.datetime.now().strftime("%Y%m%d_%H%M%S"), "items": []}
for qid, kv in fixes.items():
    old = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not old:
        print("缺题", qid); continue
    bak["items"].append({k: old[k] for k in ("id",) + cols})
    sets = ", ".join("%s=?" % k for k in kv)
    c.execute("UPDATE questions SET %s WHERE id=?" % sets, tuple(kv.values()) + (qid,))
    print("已改 #%s: %s" % (qid, ", ".join(kv.keys())))
c.commit()
p = r"data/backup/用户报3题_20261208_%s.json" % bak["ts"]
json.dump(bak["items"], open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份:", p)
