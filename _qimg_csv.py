import csv, sys
sys.path.insert(0, r"E:\jin\netclass")
OUT = r"E:\jin\netclass\data\export\图片丢失_2246981_修复_20261214.csv"
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow([])
    w.writerow(["顺带族：answer 尾部黏章节标题", "全库 177 题", "-", "-",
                "answer 抓成「三、解答题（共X小题，共Y分）」章节标题，真答案在它前面",
                "第1轮截断 96 / 清空 71；第2轮救回 21",
                "全部截断，残留 0", "-", "-", "-", "-"])
    w.writerow(["备注", "#519094/#519531/#519597", "-", "-",
                "answer 字段整段是题干（含【分析】），另一种病，本轮未处置", "-", "-", "-", "-", "-", "-"])
print("CSV 已追加")
