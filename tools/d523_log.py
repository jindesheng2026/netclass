# -*- coding: utf-8 -*-
import io
p=r"E:\jin\netclass\解析规则.md"
section="""

### 214.19 在池留档桶逐桶复核收口（D523，2026-12-18，出池 3 / 摘标 15 / 规则修复 8 / 留档确认）
- **analysis_shell 128**：解析全为公式步骤塌陷残片（连接词 ∵/∴/答：/故选 + 标点/图，公式层丢失），部分夹竖排乱序字或卷头残片；答案在位。按 §9385-A 题干完好缺解析留档，不反推解析、不剥噪声。
- **stem_answer_shell 分档（115→出池 3 / 留档 113）**：题干为答案叙述段/须知残片、answer/analysis/options 空、四字段 refs=0、rid 目录图文双丢的出池：#224570（答题须知残片）、#224589/#224598（答案段错位，rid23309 同卷漏网）。护栏：在池、无 answers 绑定、无 golden_truth、refs=0、rid 目录文件≤0；备份 `_d518_bak`（flag `bare_notice`/`stem_answer_shell_drop`）后 `pickable=0` 挂 sev1。rid 目录有整卷共享图（dir>0）但未 refs 到本题的 113 条留档，不跨题绑定图。
- **watermark_banner 分档（107→留档 93 / 误标摘标 14）**：题干含图依赖词（如图/图中/下表/示意图/装置图…）或 refs 在位的需图题留档；题干文字自足、不含图依赖词、答案与解析在位的属误标，关标 `active=0`（不改题、不回池）。注意坐标系象限/平移/统计图概念题文字自足，不依赖图；题干含表格平铺或实验装置描述的，即使无"如图"也可能需图，从严留档。
- **qtype_misjudge 分档（11→纠正 2 / 留档 9）**：题干明确"判断对错/判断对错"、答案为正确/错误/对/错/√/×、options 空的真判断题，规则纠正 `qtype='judge'`、`has_answer=1`，备份 flag `qtype_judge_fix`，关原标。其余 9 条题干是简答/默写/计算，答案"正确"/F 为错挂占位，归答案坏族留档，不改 qtype。
- **stem_has_ans 分档（9→剥除 6 / 误标摘标 1 / 留档 2）**：单小问尾部填空位被答案值填充（"实际长度大约是 15 km"…），答案字段同值在位的，按精确子串替换把答案值回填为 `____`，保留已知条件数值（如题给 15cm/创新设计 88 分/BC＝13cm 不得误剥），备份 flag `stem_has_ans_fix`，关原标。坐标题靠图、题干文字未嵌数值的误标摘标（图落地核验通过）。多小问嵌值（(1) ab=20、(3) 阴影=10，答案字段仅取一问）留档，不逐条反推。
- **死路留档确认**：tail_relic_clean 15（答案整段题干副本错位 / 选择答案 A·D 配 solve 题型 / 公式碎片塌陷 / 答案空，无可剥前缀）；img_head_unfixed 13（analysis `p<rid>t_<n>` 公式片段图未落地，题干答案在位）；stem_tail_open 4（缺步骤/小问，文本层不可重建）；stem_pure_shell 17（题干纯填空线/残片、rid 整卷共享图未绑定，不可重建题目）。
- **孤儿标清理**：出池题上残留 active 标 join `questions.pickable=0` 复核后批量 `active=0`，不回池、不改内容；清理后池外 active 孤儿标 0。
- **护栏与易误报点**：题型纠正只认题干判断句式+判断题答案词+options 空三证齐全；剥题干嵌值必须精确子串、命中唯一，已知条件数值不得误剥；rid 目录有整卷图≠本题有图，必须核四字段 refs 落地；判断题 qtype 取值 `judge`，答案合法集合 正确/错误/对/错/√/×/A·D 单字母仅在 choice 合法。
- **脚本**：`tools/d523_anl.py`（analysis_shell 抽样）、`d523_sas_tier.py`/`224598.py`/`drop_dry.py`/`drop_apply.py`（sas 分档与出池）、`d523_wm_tier.py`/`wm_strip.py`/`wm_strip_apply.py`（wm 分档摘标）、`d523_qtm.py`/`qtm_apply.py`（题型纠正）、`d523_sha.py`/`sha6.py`/`sha_apply.py`/`sha_verify.py`（嵌值剥除与核验）、`d523_trc.py`（tail_relic 复核）、`d523_orphan.py`（孤儿标清理）。
"""
with io.open(p,"a",encoding="utf-8") as f:
    f.write(section)
print("追加完成")
