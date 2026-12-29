# 金老师网校（netclass）

小学 / 初中网络培训网站。Flask 单体应用，覆盖题库解析入库 → 组卷 → 学生端答题 → 兑换码/计费。

## 运行

- 启动：双击 `启动网站.bat`（或 `python app.py`）
- 测试：`python -m unittest discover -s tests`（只用临时库，不碰 data\app.db）
- 数据：`data/`（SQLite），备份用 `backup.py`

## 质检

- `qa.py` 是质检唯一的家：`audit`（只判）/ `save`（落 `quality_flags` + block 出池）/ `repair`（按策略改写）/ `report`。
- 跑哪些规则、什么 flag、什么严重度、哪几科才跑，全看 `issue_registry` 表（`gate` 列决定是否进入库闸）；结构判据是 `Q01`–`Q13`，语义判据是 `R01`–`R16`。
- 改判据 = 改口径。动完先跑 `python tools\qa_equiv.py --n 24` 对拍，再看 `python quality_gate.py --report`。
- `quality_gate.py` / `issue_gate.py` 只是转发壳，别往里加逻辑。
- 题库业务规则：`解析规则.md`、`题库检测规则.MD`；操作说明：`使用说明.md`

## Agent skills

### Issue tracker

Issues 与 spec 以 markdown 文件存放在 `.scratch/`，不依赖任何平台账号。见 `docs/agents/issue-tracker.md`。

### Triage labels

沿用默认五个 triage 角色标签，未做改名。见 `docs/agents/triage-labels.md`。

### Domain docs

单上下文（single-context）：根目录 `GLOSSARY.md` + `docs/adr/`。见 `docs/agents/domain.md`。