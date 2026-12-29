# -*- coding: utf-8 -*-
"""本轮（§168.7）收尾台账 CSV + 总览卡"""
import csv, os
OUT = r"E:\jin\netclass\data\export"
rows = [
    ["1 入库闸门", "ingest.py [qcrules] + qc_rules.judge_all（35 条）", "全库新解析", "已接：out/type 直处置、auto 先修、flag 留痕",
     "开关 settings.qcrules_on", "ingest_20261214_pre_qcrules.py"],
    ["2 旧版 FIG 标签", "qc_rules T20 / _qc_T20.py", "5,054 行", "【FIG: → 【IMG:（图本就在盘上，只是不渲染）",
     "0", "_qc_T20_bak(5,054)"],
    ["3 图片目录错位", "_img_pairfix.py（按文件名 p<N>_ 找源卷目录）", "缺失 54,828 张", "复制到本题卷目录 52,794 张",
     "2,034 张（analysis 1,542 / answer 427 / stem 62 / options 3）", "只增文件，无库改动"],
    ["4 IMG 断头标签", "qc_rules T11 扩到 analysis/answer/options", "1,868 行", "只检出记 field，未批量修",
     "1,868（analysis 1,610 / answer 146 / stem 112）", "待逐条看文件名在盘与否"],
    ["5 折叠/纸片族", "_fold_probe.py 实测 6 例", "456 条（pdf 256 / docx 177 / doc 23）",
     "不做无校验批量裁图（自动定位成功 2/6）", "456", "建议：候选图+原卷页对照卡，人看一眼再落"],
    ["6 统一质检 35 条", "qc_scan.py --all", "首扫 4,680 行 / 3 条规则", "S05 出池 1,401、S06 出池 1,352、M02 出池 468",
     "复核 0 命中", "_qc_S05_bak/_qc_S06_bak/_qc_M02_bak"],
]
p = os.path.join(OUT, "统一质检_收尾_20261214.csv")
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["项", "判定/脚本", "命中", "处置", "残留", "备份"])
    w.writerows(rows)
print(p, os.path.getsize(p))
