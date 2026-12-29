# -*- coding: utf-8 -*-
import sys
MD = r'E:\jin\netclass\解析规则.md'
SEC = r'''

---

## 63. 入库前置质检（qc）—— 坏卷解析完当场挡在池外

### 为什么做
旧流程：解析 → 直接写 questions（pickable 按 pick_rules 算）→ 进池 → 组卷。
坏卷是在「解析完已经进了池」之后才被发现的，等于每批新解析都在往池里倒垃圾。
本节的质检把判定前移到 `ingest.save_questions()` 末尾，**解析完当场判定，不合格立即进闸 + 清零 pickable**。

### 落点
- 代码：`tools/qc.py`（`check()` / `apply()`）
- 接入：`ingest.py` → `save_questions()` 写库后调用 `qc.apply(conn, rid, status)`
- 所有解析入口（`/paper/<rid>/parse`、批量预热 WARM、脚本调 `parse_one`）都走 `save_questions`，一处接入全覆盖
- 质检异常不阻断解析（try/except 放行），避免质检 bug 卡住入库

### 判据与阈值
| 判据 | 条件 | 含义 |
|---|---|---|
| `fffd` | 题干含 U+FFFD 的题占比 > 30% | 字体缺 ToUnicode，西文字母全塌成 � |
| `mixopt` | 题干里同时出现 `A.` `B.` `C.` 的题占比 > 40% | 选项区被并进题干（坐标错位） |
| `opts` | `opts_bad=1` 题占比 > 50%（≥4 题） | 选项切分错乱 |
| `short` | 题干正文 < 8 字题占比 > 60% | 题干被切断/只剩标点 |
| `parsefailed` | `parse_status='failed'` | 解析失败只抓出零星题，题不可信 |

### 关键决策：**答案率不作拦截判据**
回测（35,489 卷池内卷）显示，按「答案率 < 20% 且 ≥5 题」挡卷会砍掉 **11,719 卷 / 248,593 题，占 33%**。
而这些是「选择题有答案、解答题答案在图片里」的正常卷，题库常态，不是缺陷。答案率交给 quality 分数排序处理。

### 回测结果（对现有池内 35,489 卷）
| 判据 | 会挡卷数 | 占比 |
|---|---|---|
| fffd | 0 | 0% |
| mixopt | 277 卷 / 3,664 题 | 0.78% |
| opts | 0 | 0% |
| short | 0 | 0% |
| （ans，已弃用） | 11,719 卷 | 33.02% |

fffd 挡 0 卷说明池内 FFFD 早就被历史规则清干净了；判据主要作用在新解析卷上。
mixopt 抽验 3 卷（1953 评分标准误入库 / 2602 题干只剩选项 / 5207 选项挤进题干）全部为真坏。

### 历史补救
`tools/qc_fix_failed.py`：清出「解析失败但题还在池里」的卷。
执行结果：**832 卷 / 1,200 题**，重灾区全是「只解析出 2 题」的专题讲义。
池内题 803,712 → 802,535。

### 局限（如实记录）
- 抓不到**题干数字错位**（1112 原本那种「如图−2是02由2一个圆柱」，中文里插裸数字），单题特征不可靠、易误伤，只能靠整卷视觉重做或人工抽验。
- 抓不到**公式矢量化**（B 级 5.7 万卷的主体问题），那是 parser 能力上限。
- 抓不到**答案语义错挂**（如 738324 的第 5–11 题答案全挂到第 12 题题干）。

### 回滚
单卷放行：`update pool_block set active=0 where rid=<卷id> and reason like 'qc:%'`，再 `update questions set pickable=1 where resource_id=<卷id>`。
批量回滚：`update pool_block set active=0 where reason='qc:parsefailed'`。

### 复跑
```
python tools\qc.py <卷id> [...]       单卷判定（不写库）
python tools\qc_backtest.py           全库回测 + 出明细 CSV
python tools\qc_tune.py               看 fffd/mix 比例分位，调阈值用
python tools\qc_fix_failed.py [--apply]
```
'''
with open(MD, 'a', encoding='utf-8') as f:
    f.write(SEC)
print('规则已追加，行数:', sum(1 for _ in open(MD, encoding='utf-8')))
