# -*- coding: utf-8 -*-
import io
fp = r"E:\jin\netclass\题库检测规则.MD"
add = """

## D192｜新增卷入库三道闸：无答案只登记、原卷题号留档、解析后自动对照

**背景**：老师口径是「解析须先确认有答案才入库、按题号顺序解析、解析后与原卷对照查明差异」。此前实现只有 qc 阈值闸门，三条都没有落。

**一、无答案卷只登记不写题**（`ingest.save_questions`）
- 判据：`status=='noanswer'` 且整卷 0 题带答案 且 `force=False`
- 动作：删该卷旧题、解除查重登记；`resources` 置 `parse_status='noanswer'`、`question_count=0`、`answer_count=0`；`parse_msg` 记「无答案卷（卷面抽出 N 题，0 题带答案）：按规则只登记不写题；补到答案后重解析即可」
- 部分有答案（≥1 题）照常入库，`status='parsed'` —— 按答案率挡卷会误伤，qc 注释早有结论（会砍 33%）
- `force=True`（老师手动点「重新解析」）放行，属人工意图
- **存量不动**：15,170 份 noanswer 卷、213,776 题（其中 149,717 可抽）是历史遗留，本闸门只对新解析生效；要清算另议

**二、`src_seq` 记原卷题号**
- `questions` 加 `src_seq`（迁移时 NULL 补 `seq`，已回填 1,040,457 条）
- `parser.parse_lines` 的调用改 `keep_num=True`（parse_resource 主路径 + try_multi_set 内各一处），`_num` 一路带到 `save_questions`
- 写入 `src_seq = q['_num']`，无题号卷回退 `seq`
- 意义：`seq` 是解析后 1..N 重编，原卷印的题号一旦丢了就没法和卷面对；分块解析的卷（如 738609 六个专题各自从 1 起）只有 `src_seq` 能还原

**三、解析后自动对照**
- `ingest.paper_check()`：重号、少量断号（≤1/6）并进 `parse_msg`（「对照：重号 N 处」），正常卷不加噪音
- `ingest.write_diff()`：逐题对照表写 `data/export/卷{rid}_对照.csv`，列＝入库序号／原卷题号／题型／题干前 60 字／题干字数／有无答案／选项数，老师可拿原卷逐号核
- 只留证据，不阻断入库

**验证**
- 构造：733014（9 题 0 答案）走 `save_questions` → 返回 `noanswer`、题 0、msg 正确；`parse_one` 对 noanswer 卷返回「已解析」，不会每轮重跑
- 真实：731845 重解析出 7 题 3 答案 → `parsed` 正常入库（说明旧代码漏抽了它的答案）
- 测试后两卷均已按备份回滚；总题 1,040,457、可抽 786,195 与改前一致；重启后 39 路由冒烟 0 异常

**教训**
1. 闸门只挡「整卷 0 答案」；「部分有答案」必须放行，否则整卷被拒、把好题也一起扔了
2. 存量不清算：老 noanswer 卷的题已在池里，动它就是另一件事，得单独问
3. 「学生版」卷重解析会掉题（6192：库内 20 题/14 答案 → 现解析只认 11 题/0 答案，答案是历史搬运来的，不是解析能力）。这类卷重解析前必须备份
4. `detect_answer_start` 对完全没有【答案】标记的卷仍会编造答案区（6192 判到第 61 行＝第 15 题，后半卷被当答案吞掉）。既有缺陷，另案处理
"""
with io.open(fp, "a", encoding="utf-8") as f:
    f.write(add)
print("已追加 D192，总行数:", sum(1 for _ in io.open(fp, encoding="utf-8")))
