# -*- coding: utf-8 -*-
import io
fp = r"E:\jin\netclass\题库检测规则.MD"
add = """

## D193｜智能组卷：卷型默认题量可以改

**背景**：老师原话「智能组卷默认设置已经修改，要允许修改」。此前深圳中考卷型给出的题量是死的——前端 `applySpec()` 把四个数量框设成 `readOnly` 并盖灰底，后端 `practice_build` 在 `layout=='exam'` 时直接 `quota.update(spec['quota'])`、完全不读表单值。默认值改了也没意义，老师改不了。

**改动**
1. `templates/practice_build.html`
   - `applySpec()` 不再设 `readOnly`、不再盖灰底，卷型只负责填默认值。
   - `headText()`：当前值偏离卷型默认时显示「选择题（自定义 8 题 × 1.5 分）」，不偏离时仍显示标准结构。
   - `recalc()`：偏离时提示「已自定义题量：N 题，按卷型每题标准分计约 M 分」。
   - 卷型说明旁加一句「下面的题量可以直接改」。
2. `app.py`
   - 新增 `_spec_kind_score(spec)`：从 `sections` 汇总每个题型的每题标准分。化学得 `choice 1.5 / solve 7.5`，物理得各自的分值。**自定义题量时必须用它给分**，否则化学选择题会落到 `KIND_SCORE` 的 3 分。
   - `exam` 模式下读表单四个数量，与 `spec['quota']` 逐项比较，任一不同 → `custom_qty=True`。
   - `custom_qty` 时 `segs` 退化为按题型整类抽（不再按模板分段），`plan_scores` 用 `spec_score` 填。
   - `cfg`：未改 → `layout='exam'`、`target_total=spec.total`（行为与改前完全一致）；改过 → `layout='free'`、`custom=True`、`target_total=实际合计分`。
   - 四项全填 0 时回退卷型默认，防止出空卷。
   - 自由配题（无卷型）时也写 `scores`，数值来自 `KIND_SCORE`，与旧行为等价。

**验证**（2026-12-07，九年级化学）
- 默认提交 `10/0/0/4`：草稿 14 题、45.0 分，四类细分齐全（科普阅读 / 实验探究 / 工艺流程 / 综合计算），`layout=exam`、无 `custom` —— 说明原结构一点没动。
- 自定义提交 `8/0/0/3`：草稿 11 题、34.5 分（8×1.5 + 3×7.5），`layout=free`、`custom=True`。
- 草稿页 200；两张测试草稿已删；重启后 39 路由冒烟 0 异常。

**已知边界**
- 自定义题量时解答题是按「解答题」整类抽，不再强制四类各一题。要保四类结构就别动数字、直接提交。
- 分值按题型平均值给（化学解答 7.5 分），与真卷四类 6/8/8/8 有细微出入；预览页仍可逐题改分。
"""
with io.open(fp, "a", encoding="utf-8") as f:
    f.write(add)
print("D193 已写入，总行数:", sum(1 for _ in io.open(fp, encoding="utf-8")))
