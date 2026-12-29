# -*- coding: utf-8 -*-
import sys, csv, json
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\图片丢失_2246981_修复_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    b = c.execute('select resource_id,seq,stem,answer,analysis,images from _qimg15_bak where id=2246981').fetchone()
    n = c.execute('select q.resource_id,q.seq,q.stem,q.answer,q.analysis,q.images,r.name from questions q join resources r on r.id=q.resource_id where q.id=2246981').fetchone()
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题号', '卷名', '卷ID', '题序', '病因', '旧题干', '新题干', '旧答案', '新答案', '旧images', '新images'])
        w.writerow([2246981, n[6], b[0], b[1],
                    u'折叠几何题的配图整张丢失：stem 无【IMG:】、images 为空；answer 还错抓成下一节板块标题「三、解答题（共 7 小题，共 55 分）」，analysis 为空',
                    (b[2] or '').replace('\n', ' ⏎ '), (n[2] or '').replace('\n', ' ⏎ '),
                    b[3] or '', n[3] or '', b[5], n[5]])
    print('台账 →', OUT)

RULE = u'''

--------------------------------------------------------------------------------
## §162 图片丢失 #2246981（20261214）

题：`将纸片△ABC 沿 DE 折叠使点 A 落在点 A′处，若∠1=80°，∠2=28°，则∠A 的度数为____`（深圳实验学校中学部七下期中 seq15）。

### 162.1 病历

字段实况：`stem` 只有题干文字（无 `【IMG:】`）、`images=[]`、`analysis=''`、`answer='三、解答题（共 7 小题，共 55 分）'`。

三处都错：

1. **配图整张丢失**。折叠类几何题离开图无法作答——`∠1`、`∠2` 都是标注在图上的角。原卷 p3 第 15 题下方紧跟一张「矩形 ABCD + 折痕 DE + A′」的示意图，而库里 `images` 是空的。
2. **answer 抓的是板块标题**。原卷 p3 第 15 题下面就是「三、解答题（共 7 小题，共 55 分）」，切题时把这句话当成答案抓走了。
3. **analysis 为空**。

### 162.2 处置

- 从原卷 p3 裁配图（`fitz.get_pixmap(dpi=300, clip=…)`），存 `data/media/742343/p742343_015.png`；
- `stem` 末尾补 `【IMG:p742343_015.png】`，`images` 写 `["p742343_015.png"]`；
- `answer` 重算：

```
折叠性质 ⇒ ∠AED = ∠A′ED
∠2 = ∠AEA′ = ∠AED + ∠A′ED = 2∠AED = 28°  ⇒ ∠AED = 14°
C、D、A 三点共线 ⇒ ∠ADE = 180° - ∠1 = 100°
∠A = 180° - 100° - 14° = 66°
```

- `analysis` 按上面四步写全。

备份 `_qimg15_bak`（1 行）。

### 162.3 裁图两个坑（都会直接影响渲染尺寸）

1. **框太宽 → 图片被压到 160px**。第一版裁了 `x 0.04~0.80`（452pt 宽），图片宽高比 3.58，触发 `render_q:866` 的 `ratio>=2.5 → min(6em,160px)`，页面上显示成一个 200px 的小方块，看不清。
   **正解**：裁框要贴着图形本身。收到 `x 0.04~0.455`（244pt 宽）后宽高比降到 1.93，走 `870` 的 fig 兜底档，给到 `min(16em,220px)`，正常。
2. **框太高 → 把下一节板块标题裁进来**。第一版 `y 0.700~0.880`，图里带进了「三、解答题（共 7 小题，共 55 分）」和「16. 计算下列各题」。收到 `0.850` 才干净。

**通用做法**：几何配图裁框应同时满足 `宽高比 ∈ [1.2, 2.5]` 与「不含任何印刷文字」，前者决定渲染档位、后者决定干净度。

### 162.4 同族扫描

```
pickable=1 且 (stem like '%如图%' or '%图中%' or '%下图%' or '%所示%' or '%将纸片%' or '%折叠%')
且 stem 不含 '【IMG:' 且 images='[]'
```

→ **5,077 题**（其中折叠/纸片题 **202** 题）。清单 `图片丢失_同族_20261214.csv`。

**未批**。这个面太大且含大量「如图」只是行文习惯、题干本身自足的题（`如图，某同学跳远…PB=3.3米` 之类），判据分不出「必须有图」与「可以无图」。真正可批的只有折叠/纸片这 202 题，但也需逐题确认原卷是否有图。

### 162.5 结论

`answer` 抓到「三、解答题（共 X 小题，共 Y 分）」这类句子的，全库应单独扫一遍——这是**章节标题被当成答案**的固定形态，比「图片丢失」更容易自动化。
'''
p = r'E:\jin\netclass\解析规则.md'
with open(p, 'a', encoding='utf-8') as f:
    f.write(RULE)
print('规则 §162 已写，总行', sum(1 for _ in open(p, encoding='utf-8')))
