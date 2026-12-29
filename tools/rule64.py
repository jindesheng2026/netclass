# -*- coding: utf-8 -*-
"""rule64.py —— 追加解析规则第 64 节：存量题库体检机制"""
import io
p = r'E:\jin\netclass\解析规则.md'
txt = open(p, encoding='utf-8').read()
if '## 64.' in txt:
    print('已存在第 64 节，跳过')
    raise SystemExit

sec = r'''

---

## 64. 存量题库体检机制（health_check / fix_health）

### 定位
与第 63 节的入库前置质检互补：
- 第 63 节：新卷解析入库时挡坏卷（`qc.apply`，挂在 `save_questions`）
- 本节：对**已在池内**的题做例行体检，20 秒扫完 76 万题，出清单并分档处置

### 工具
```
python tools\health_check.py                全库体检，出 体检汇总/体检明细 CSV
python tools\fix_health.py                  只统计各档规模，不动库
python tools\fix_health.py --apply A        字段规整（不改题意）
python tools\fix_health.py --apply B        废题出池
python tools\fix_a1_big.py [--apply]        >60 题汇编卷分值归一
```

### 判据（22 条 / 六类）与四档处置
| 类别 | 判据 | 处置 |
|---|---|---|
| 题面 | 题干含替换符 `\ufffd` | auto_block |
| 题面 | 题干只剩选项行（整段丢失，只剩 `A. lonely B. happy`） | auto_fix（出池） |
| 题面 | 题干尾部选项残壳（带文字） | manual |
| 题面 | 题干过短（<6 字） | manual |
| 题面 | 题干是解答开头（`解：`/`证明：`） | auto_fix |
| 题面 | 题干含广告（机构名/公众号/扫码） | auto_fix |
| 选项 | 选项数异常（<2 或 >5） | manual |
| 选项 | 选项重复（折叠空格后比较） | auto_fix |
| 选项 | 选项含题干残留（`故选`/`解析`） | manual |
| 答案 | 答案缺失 | keep |
| 答案 | 答案含解析粘连（`AC 解析：…`） | auto_fix |
| 答案 | 答案带标点/小写（`B。`/`c`） | auto_fix |
| 答案 | 答案非法（根本不是字母） | manual |
| 答案 | 答案超出选项数 | auto_fix |
| 答案 | 答案全卷雷同（≥8 题全同） | manual |
| 解析 | 解析题号不符 | keep |
| 解析 | 解析为空 | manual |
| 配图 | 配图缺失（引用文件不存在） | auto_block |
| 配图 | 配图未引用 | manual |
| 结构 | 题号重复或断裂 | manual |
| 结构 | 卷题数异常（>60 题，汇编非试卷） | manual |
| 结构 | 分值异常（≤0 或 >30） | auto_fix |

### 2026-12-05 首轮实测
- 修前池内 **770,052 题**，修后 **761,534 题**（净减 8,518）
- A 档 45,493 处：分值 38,922、答案标点 5,049、答案粘连 198、题干尾部空壳 1,324
- B 档 8,522 处：题干整段丢失 8,474 题出池，其中 48 卷整卷进闸（`reason='qc:stemlost'`）
- 汇编分值归一：960 卷 / 117,265 题，统一 1 分/题
- 组卷回归：九年级数学、八年级物理、七年级语文各 20 题正常

### 判据假阳性（三个坑，必记）
1. **多选题答案 `AC`/`BC`/`ABC` 不是"带标点"**
   判据必须先去标点再比长度：`core = re.sub(r'[\s。\.、,，]','',ans).upper()`，
   `fullmatch(r'[A-H]{1,6}', core)` 才算合法。只用 `^[A-H]$` 会误报 4,966 条。
2. **语文卷选项里的"解析"是正常释义词**
   `选项含题干残留` 必须排除 语文/政治/历史/地理 四科，否则全是误报。
3. **>60 题的卷是知识点汇编，不是试卷**
   给它们按 8 分/题补分，抽 20 题就是 160 分总分。
   这类卷分值统一 1 分，不做整卷遮挡（题本身可用）。

### 剩余问题（已知，暂不动）
- 答案缺失 368,089 题 / 32,000 卷（48.3%）——题干可用，70% 连解析里也没答案，按 quality 排后
- 解析为空 207,302 题 —— 原 PDF 解析是图片或未收，文本层补不出
- 解析题号不符 1,014 题 —— 材料题组结构，搬移会配错
- 题号重复 14,296 题 —— 其中"同卷题干完全相同"可去重，seq 断裂不动
- 题干含广告 499 题 —— 规则已明确，等用户点头才写清理器（此前明确拒绝过）

### 回滚
```sql
-- 解除单卷闸
update pool_block set active=0 where rid=<卷id> and reason='qc:stemlost';
update questions set pickable=1 where resource_id=<卷id>;
-- 恢复被踢的题（全部）
update questions set pickable=1 where pickable=0 and resource_id=<卷id>;
```
分值改动无备份（原值本就是 0），如需恢复按题型重设。
'''
with open(p, 'a', encoding='utf-8') as f:
    f.write(sec)
print('已追加第 64 节，当前行数:', len(open(p, encoding='utf-8').read().splitlines()))
