# -*- coding: utf-8 -*-
import os, time
from PIL import Image, ImageDraw, ImageFont

EXP = r"E:\jin\netclass\data\export"
RULE = r"E:\jin\netclass\解析规则.md"
STAMP = "2026-12-15"

MD = f"""# D425 选择题/填空题 answer 字段装了「解析」

## 一、口径先修正：solve 题的解答过程不是缺陷
D424 曾把 267 条「answer 装解析」的题一并标 `txt_bad`，其中 134 条其实是 solve 题——**solve 题 answer 存解答过程是正常形态**。本批先从 `_d424_badans_bak` 恢复这 134 条的 `txt_bad/txt_reason`，把缺陷收窄到 `choice / fill / judge`。

## 二、缺陷集合与处置
判据：`qtype in ('choice','fill','judge')` 且 answer 以 `【分析】【解析】【详解】【解答】` 或 `分析:/分析：/解答:/解答：/解：/点评:` 开头，或正文含 `【分析】【详解】【解析】`。

候选 **1,504** 题（choice 551 / fill 722 / judge 231），分两档：

| 档 | 数量 | 处置 |
|---|---|---|
| 能从 answer 里抠出可用答案 | **589** | 回写 answer，清 `txt_bad` |
| 抠不出（整段是解题过程或题干本身） | **915** | `pickable=0 + txt_bad=1 + txt_reason='答案字段是解析(无法判分)'` |

589 = 586（主轮：`【答案】X` / `故答案为...` / `答案为...` 优先，choice 再取 `故选X`）+ 3（补充回收：fill 题答案以「故选X」结尾且 `options` 非空）。

抠取收紧过程：初版按「40 字以内即可」抠出 674 条，抽查发现混入 `（1）如图`、`略`、`见解析` 这类垃圾；加 JUNK 名单（如图/略/见解析/【IMG/（1）/(1)/①②/…）并把上限收到 30 字、choice 必须单个 A–D 后降到 **586**。

## 三、典型案例
- 抠成功：`298256` fill → `导体；断开；接通`（原答案：`解：...故答案为：导体；断开；接通`）
- 抠成功：`523662` fill → `ACD`（多选，原答案以 `【答案】ACD` 起头）
- 抠成功：`452644` fill → `相等`
- 抠不出：`287840` choice —— answer 整段其实是**题干**（`（2014·揭阳）小瑛用图甲...`），不是解析也不是答案，出池
- 抠不出：`344586` choice —— answer 是含公式图引用的题干残块，出池

## 四、24 条特殊情形（仍出池）
answer 以「故选X」结尾、但 `options` 为空（题型被标成 fill）。字母能取到，可**题目本身没选项**，学生无法作答 → 保持出池，等「选项未切分」批次处理。

## 五、验收
- 备份表 `_d425_ans_bak`：**1,504** 条（answer/pickable/txt_bad/txt_reason 可整批回滚）
- 出池总数：**441,978**（本批净增 915）
- 残留判据命中 784 条，**全部已在池外**（answer 原样留档，作为解析记录）
- Golden 真值：**10 通过 / 0 失败**
- 基线 34,856 卷：**1 卷变化** —— `739664`（《02-图形中的排列规律》），卷内 4 题全部在池外（3 题此前已出池，本批把最后 1 题 `2118201` 出池）。该题 answer 是完整解题过程、`options` 为空，属上节 24 条同类，出池正确；卷变空是结果而非内容被改坏
- 引擎指纹未变：`21d5c47a622d`

## 六、附带发现（未在本批处理）
全库 **6,519** 题 `pickable=1` 且 `options` 为空、但题干里内嵌了 `A．…B．…` 选项（其中 fill 类型 1,331 题）。这是「选项未切分」的独立缺陷，规模够一批，建议单独立 D426。
"""

md_path = os.path.join(EXP, f"D425_答案字段是解析_{STAMP}.md")
open(md_path, "w", encoding="utf-8").write(MD)

# ---- 交付卡 ----
rows = [
    ("判据口径", "缺陷只算 choice/fill/judge；solve 的解答过程是正常形态"),
    ("先修误标", "回滚 D424 的 134 条 solve 误标（已从备份恢复）"),
    ("候选", "1,504 题（choice 551 / fill 722 / judge 231）"),
    ("抠出答案回写", "589 题（586 主轮 + 3 补充回收）"),
    ("抠不出→出池", "915 题（pickable=0 + 答案字段是解析(无法判分)）"),
    ("收紧代价", "初版 674 条 → 剔除「（1）如图」等垃圾 → 586 条"),
    ("残留", "784 条命中判据但全在池外，answer 原样留档"),
    ("24 条特殊", "答案以「故选X」结尾但 options 为空 → 无法判分，仍出池"),
    ("附带发现", "6,519 题选项内嵌题干、options 为空（待 D426）"),
    ("验收", "真值 10/10；基线 34,856 卷，1 卷变空（739664 全题出池）"),
]

W, H = 1180, 900
img = Image.new("RGB", (W, H), "#ffffff")
d = ImageDraw.Draw(img)
fb = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 40)
ft = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 22)
fs = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)
fm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 26)

d.rectangle([0, 0, W, 96], fill="#0f2a43")
d.text((44, 28), "D425 块：选择题/填空题 answer 装了「解析」", font=fb, fill="#ffffff")
d.text((44, 118), "金老师题库 · 2026-12-15 · 1,504 题分流：能抠出答案就回写，抠不出一律出池", font=ft, fill="#5a6b7b")

y = 168
for k, v in rows:
    d.rectangle([40, y, W - 40, y + 52], fill="#f4f7fa")
    d.text((60, y + 12), k, font=fm, fill="#0f2a43")
    d.text((300, y + 14), v, font=fs, fill="#243746")
    y += 60

d.rectangle([40, H - 96, W - 40, H - 40], fill="#eaf3ec")
d.text((60, H - 84), "可回滚：_d425_ans_bak 1,504 条｜引擎 21d5c47a622d 未变｜Golden 真值 10/10", font=fs, fill="#1d5b31")

png_path = os.path.join(EXP, f"D425_答案字段是解析_{STAMP}.png")
img.save(png_path)

# ---- 规则追加 ----
sec = """

### §D425 选择题/填空题 answer 装了「解析」（2026-12-15）
- 先定口径：**solve 题 answer 存解答过程是正常形态**，缺陷只针对 `choice/fill/judge`。D424 曾误标 134 条 solve，已从 `_d424_badans_bak` 回滚——凡遇「answer 像解析」，先看题型，再做处置。
- 缺陷判据：`qtype in ('choice','fill','judge')` 且 answer 以 `【分析】【解析】【详解】【解答】` 或 `分析:/分析：/解答:/解答：/解：/点评:` 开头，或正文含 `【分析】【详解】【解析】`。
- 两档处置：能从 answer 里抠出可用答案 → 回写 answer；抠不出（整段是解题过程、或 answer 其实是题干/题干残块）→ `pickable=0 + txt_bad=1 + txt_reason='答案字段是解析(无法判分)'`。
- 抠取次序：`【答案】X` → `故答案为：X` → `答案为：X` → choice 取 `故选X`；值 ≤30 字、不含解析词（分析/解析/详解/∵/∴/设/由题意）、不含 JUNK（如图/略/见解析/【IMG/（1）/(1)/①②/…）。
- choice 的取值必须是**单个 A–D**；「40 字以内就算答案」的宽口径会放进 `（1）如图` 这类垃圾，实测 674 → 收紧后 586。
- fill 题答案以「故选X」结尾且 `options` 非空时，可回收该字母（本批 3 条）；`options` 为空则无法判分，仍出池（本批 24 条）。
- 卷级影响：出池可能使某一卷**在池题数归零**，Golden 基线会报该卷 `n→0`。属正常结果（如 739664：4 题全在池外），不算内容被改坏，报告里必须逐卷说明。
- 附带发现（未处置）：6,519 题 `options` 为空却在题干内嵌 `A．…B．…`，属「选项未切分」独立缺陷，须单独立批。
"""
if "§D425" not in open(RULE, encoding="utf-8").read():
    open(RULE, "a", encoding="utf-8").write(sec)
print(md_path)
print(png_path)

