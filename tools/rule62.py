# -*- coding: utf-8 -*-
import sqlite3

DB = r'E:\jin\netclass\data\app.db'
MD = r'E:\jin\netclass\解析规则.md'

c = sqlite3.connect(DB)
c.execute("update resources set dup_of='1112' where id in (1120,17398)")
c.commit()
print('答案卷 1120/17398 -> dup_of=1112')

SEC = r'''

---

## 62. 视觉重解析（人工看图转写）—— 唯一能救坏卷的路径

### 结论先行
- parser 重跑无效（见第 61 节），文本层塌陷的卷只能靠「渲染成图 → 看图转写」。
- 单卷实测：1112（试卷 22 题 6 页 + 答案 7 页）约 50 分钟、约 45 次工具调用，产出 22 题全可用、quality 100。
- 全量不可行：池内 noanswer 卷 10,990 卷，约 7,271 卷同目录有答案文件；仅深圳本地就 5,260 卷。按 50 分钟/卷，20 卷 ≈ 17 小时，5,000 卷 ≈ 4,200 小时。**只做精选，不做全量。**

### 适用判据（四条都满足才值得做）
1. 是真考卷（月考/期中/期末/联考/中考真题），不是练习册章节汇编；
2. 同目录有配套答案文件，文件名与试卷名相似度 ≥ 0.72（**自动匹配仍有 10~20% 误配，必须人工确认**）；
3. 题数 8~30（40 题的卷重做成本翻倍）；
4. PDF 图清晰，非扫描糊图。

### 操作流程（1112 为样板）
1. 挑卷：`python tools\pick_highval.py` → `data\export\视觉重做候选_20261205.csv`
2. 渲染试卷：`python tools\render_page.py <卷id> 1,2,3 200`
3. 逐页读图转写题干与选项。文本层 FFFD 时西文字母全丢，**以图为准**。
4. 取答案：`python tools\dump_text.py <答案卷id> > data\export\ans.txt`。答案页字母塌陷但数字和中文正常，足够抽出最终答案。
5. 核对裁图：`data\media\<卷id>\` 有旧解析裁好的图，但**文件名顺序 ≠ 选项顺序**，必须逐张看图确认 A/B/C/D 对应关系（1112 是 A=p1_4、B=p1_3、C=p1_2、D=p1_1，恰好倒序）。
6. 写 `tools\build<卷id>.py`（模板见 `tools\build1112.py`），先预演再 `--apply`。
7. 核验两道：`python tools\stage1_verify.py <卷id>` 要出现「可用=N」；再截图 `/paper/<卷id>` 看实渲染。

### 踩坑清单（全部踩过，别再踩）
- **score 必须写成 real**：写成文本 `'[3]'` 会让 `/paper/<id>` 直接 500 Internal Server Error。
- **cond_bad / opts_bad 旧标记必须清零**，否则卷页显示「另有 2 题不宜组卷」，总分卡在 94。
- **dup_of 可能反向**：1112 原本 dup_of=17143（那份 quality 只有 9 的烂副本）。修好的卷要 `dup_of=NULL`，再把烂副本指过来。
- **选项图必须用 `【FIG:】` 而不是 `【IMG:】`**：IMG 会按行内公式压到 1.7em，四个选项变成邮票。
- **选项是纯图时 options 写 `[]`**，题干里补一句「（各选项图形从左到右依次为 A、B、C、D）」。写 `[" "," "," "," "]` 会在题下堆 4 个空 A/B/C/D 标签。
- **parse_status 用 `'visual'`**：`templates/paper.html` 已加分支显示「已人工视觉重解析 N 题，全部带答案」。
- 答案卷本身也可能是坏的（1120/17398 就是），只当答案源，`dup_of` 指向主卷。

### 实测成本
| 项 | 量 |
|---|---|
| 单卷（22 题 6 页 + 答案 7 页） | 约 50 分钟 / 45 次工具调用 |
| 单卷产出 | 22 题全可用，quality 100，组卷池 +22 |
| 20 卷 | 约 17 小时 |
| 深圳全部 5,260 卷 | 约 4,400 小时（不可行） |

### 样板卷
- **1112**「2022年4月质量检测 初三数学（试卷）」：修复前 22 题题干全错位、0 可用；修复后 22 题、22 答案、quality 100、可组卷。答案源 1120。
'''

with open(MD, 'a', encoding='utf-8') as f:
    f.write(SEC)
print('规则已追加，当前行数:', sum(1 for _ in open(MD, encoding='utf-8')))
c.close()
