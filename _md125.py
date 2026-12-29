# -*- coding: utf-8 -*-
md = r'E:\jin\netclass\解析规则.md'
add = u"""

---

## §125 图太小：细长条被当行内公式压到 0.95em（#1724363，渲染层 D255）

**报单**：#1724363「图太小」。`rid=735140`（九年级 `01-相反数-重难点题型.docx`，滨海新区期中，数轴相反数），choice，答案 A。

### 一、根因

图 `p735140_001.png` 位图 **214×45**（docx 内嵌，分辨率不可提高）。`imgkind.kind()` 判定链：
`ratio=4.76 < 6.0`（不进细长条）→ `w*h=9630 < 12000`（不进 fig）→ `w=214 < 500`（不进 wide）→ `w*h=9630 > 6000`（不进 sm）→ 兜底 **`eq`**。

`render_q` 对 `kind in ('eq','sm')` 且无 style 的图调用 `_eq_style()`：`em = min(1.9, max(0.85, 0.8/_ink_ratio))`，本图 `_ink_ratio≈0.84` → **`max-height:0.95em` ≈ 14px 高、67px 宽**，整条数轴缩成一条线，刻度与 A/B/C/D 全糊。

### 二、改法（D255，`app.py` 渲染层）

`render_q` 内 `kind in ('eq','sm') and not style` 分支前置一层判断：

```
if (_figure_hint(s) and _pw4 >= 160 and 0 < _ph4 <= 80
        and _pw4/float(_ph4) >= 2.0 and len(IMG_RE.findall(s)) <= 3):
    style = ' style="width:%dpx;max-width:100%%;height:auto;vertical-align:middle"' % min(900, max(_pw4, _pw4*2))
else:
    style = _eq_style(rid, fn)
```

五条同时成立才算「细长条插图」：题干有图语义线索（`_figure_hint`：如图/坐标系/抛物线/统计图/电路…）、位图宽 ≥160、高 ≤80、宽高比 ≥2.0、全题图 ≤3 张。214×45 → **428×90**，原样清晰。

### 三、影响面（抽样 600 题，数学池题干含 `【IMG:`）

前提成立（图≤3 且 figure_hint）104 题，命中新分支 **4 题（3.8%）**：`#565`(165×80)、`#7467`(225×72)、`#7472`(471×64)、`#7476`(736×76)。
复核这 4 题**仍走各自原分支**（`#565` max-height:1.51em、`#7472` 64px、`#7476` 1.7em），**只有落进 `eq` 兜底的才被改**，误伤面为零。

### 四、边界

- 原图分辨率就是 214×45，**放大只能靠浏览器插值**，矢量重建在禁止清单内（与 §110 同）。
- 窄公式图（<160 宽，如 `ax²+bx+c`、`k/x`）不触发，仍按行内公式高度显示。
- 高清长条公式（宽≥1200）不触发（高 >80），走原有 `strip` 档。
- **app.py 改动需重启 Flask 才生效**；本轮已重启（8000 端口）。

### 五、回滚

删除 `app.py` 该分支新增的 4 行判断、恢复 `style = _eq_style(rid, fn)` 单行；本次不写库，**无备份表**。
"""
with open(md,'a',encoding='utf-8') as f: f.write(add)
lines = open(md,encoding='utf-8').read().count('\n')
print('md lines now:', lines)
