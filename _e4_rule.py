import io
p=r"E:\jin\netclass\解析规则.md"
t=open(p,encoding="utf-8").read()
assert "D400" not in t, "已写过"
add = """

---

## D400 引擎指纹（2026-12-14）

**问题**：同一份原卷被不同版本的 parser 抽出的结果不同，但库里不记「这卷是哪个版本抽的」。
于是每次改代码，无法回答「哪些卷受影响、需不需要重跑」，只能等老师在用的时候碰到。

**做法**：`engines.py`
- 对 14 个决定「同一份卷会被抽成什么样」的模块取 sha1 前 12 位合成 version：
  textkit / parser / qclean / stemjunk / knowledge / dedupe / answer_carry / ans_parse /
  ans_split / normalize / qmath / formula_gate / qc_rules / ingest
- `resources.parser_ver` 列记版本；`parse_one()` 解析成功即写入
- 存量卷留 NULL，一律按 stale 处理（即「从未按当前引擎跑过」）
- `is_stale(ver)`：NULL / 空 / 不等于当前指纹 → True

**边界（必须记住）**：指纹只覆盖解析链路。后处理清洗脚本（qc_fix / 各类 `_apply.py`）
直接改库内字段但没改引擎时，parser_ver 不会变——这类改动必须自己留台账，
**不能指望指纹发现**，只能靠 D401 基线兜住。

**队列**：`stale.py`
- `python stale.py` 总览 / `--list N` / `--queue N`（导 JSON）/ `--detail`
- 优先级：学段（初中→小学→高中）→ 学科（数学→物理→化学）→ 解析版教师版优先 → 题数降序 → id

**基线数据**：有题卷 49,734，全部 stale（版本不符 0）；池内题 706,688。

---

## D401 Golden 回归集（2026-12-14）

**问题**：改 A 伤 B，只能抽看几条，剩下的等用户报。改成「上线前自动比对」。

**两层**：

1. **真值层 `golden_truth`**：老师报过、逐字对照原卷修好的题，stem/answer/analysis 冻结为硬真值。
   任何重解析或清洗脚本改掉它，就是错，不商量。种子在 `data/golden/truth_seed.json`。
2. **基线层 `golden_base`**：全库卷级签名（题数 + 各题 stem/answer/analysis 长度 + qtype 的 sha1）。
   不判对错，只发现「未预期的大面积改动」。

**用法**：
```
python golden.py seed        冻结 truth_seed.json 里的题
python golden.py snapshot    全库拍基线（一条 SQL，34,855 卷 7.5 秒）
python golden.py check       双校验，差异非 0 退出码 1
python golden.py check --rid 739072   单卷：库内现状 vs 当前引擎重解析
python golden.py status      规模与引擎版本
```

**规矩**：改解析引擎、跑批量清洗脚本，先跑 `golden.py check`；差异不为 0，不许上线。

**已验证**：给任意一题加 1 个字符 → 基线立刻报出该卷、退出码 1；
改 #2100421 的 answer → 真值 9 通过 1 失败并直指题号；还原后恢复 0。

**已暴露**：#739072 的表格题重解析后数字仍被切成 wmf 图片占位，
说明「表格只剩表头」不是清洗脚本删的，是公式对象没文字化——须由「按卷重解析 + 审差异」收敛。
"""
open(p,"a",encoding="utf-8").write(add)
print("已追加，当前字节数", len(open(p,encoding="utf-8").read()))
