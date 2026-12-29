# -*- coding: utf-8 -*-
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '解析规则.md')
TXT = '''

## D403 可重放流水线（路线 2，2026-12-15）

**问题**：`save_questions` 里那条链（15 步）本身就是流水线，但它**不能在库外预演**——
想验证改动只能真跑，真跑就改库、换 qid、删旧题。于是每次修缺陷都是「上线即生效」，
出问题再写个脚本事后补，补完又撞上另一族判据。这就是反馈了几十次仍修不完的机制。

**做法**：`replay.py` 建一个同结构的小库（DDL 照抄正式库 `sqlite_master`，不用 `db.SCHEMA`，
后者缺 `sz_set` / `parser_ver` 等后加列），把**这一卷的 resources 行 + 当前 questions**
一起装进去，`db.DB_PATH` 临时指向它，直接调 `ingest.parse_one(rid, force=True)`。
正式库只读。预演结果 = 真重解析会写进去的东西，逐字可比。

**为什么必须带上「当前 questions」**：`answer_carry.snap/fill` 靠同 rid 的旧题回填答案。
空库预演会漏掉这一步，答案全空，差异全是假的。

**确定性（可重放的前提）**：同一卷跑两遍，沙盒结果必须逐字相同。
实测卷 739072、740660 两遍各 10 / 17 题，差异 **0**。不一致就说明链里有随机或外部状态，不能进批量。

**判定闸（不认颜色、不认概率，只认结构）**，`verdict()`：
- 硬伤：题数掉 >30%，或答案丢失 ≥10% → **别换**
- 软伤：有答案丢失 / 题干缩水 >30% / 选项丢失 → **别换**（无净收益时）
- 净收益：答案补回、题干补全、题型纠正，且无软伤 → **可换**
- 两者都有 → **人工看**
- 只有解析文字或 pickable 变化 → **不动**

**落库（不换 qid）**：`--apply` 只在结论为「可换」（或 `--force`）时执行。
按 `src_seq` 对齐：命中的题**原地 UPDATE，保留原 id**（引用不断）；
沙盒多出的题插新行；库里多出来、沙盒没有的题只 `pickable=0` + `txt_reason` 留痕，不删。
落库前先 `_replay_<rid>_bak` 整卷备份。

**实测口径（8 卷初中数学，seed 20261215）**：库 157 题 / 沙盒复现 169 题 / 逐字全同 50（31.8%）；
答案丢 22、答案补 5、题干缩 2、题干补 3；结论 **别换 7 卷 / 人工看 1 卷 / 可换 0 卷**。
→ 这一批的现状比当前引擎更好，批量替换只会更差。闸门有效。

**落库往返测试（卷 15923）**：记现状 → `--apply --force` 落库 → id 保留 3/3、计数不变
→ 从备份表还原 → 逐字复原「是」→ `golden.py check` 仍 10 通过 / 34,855 卷基线 0 变化。

**用法**：
```
python replay.py --rid 739072                 预演单卷（只读）
python replay.py --rid 740660 --det           同卷两遍验确定性
python replay.py --rand 8 --grade 初中 --subject 数学 --json data\\export\\x.json
python replay.py --rid N --apply              结论可换时才真的落库
```
'''
with open(R, 'a', encoding='utf-8') as f:
    f.write(TXT)
print('已追加 D403，文件大小', os.path.getsize(R))
