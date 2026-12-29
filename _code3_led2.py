# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\图和文字不匹配_三题_修复_20261214.csv'

NOTE = {
 1285118: (u'图与文字本身一致，但同一句把 6cm/16cm/B/A/A/B 全切成 6 张行内公式图，'
           u'渲染成 4 种不同字号（B 顶成 90px、6cm 只有 40px），视觉上完全的“图和文字对不上”；'
           u'answer 的「10」被抽成「##」只剩「## 厘米」',
           u'整句文本化，只留圆柱配图 p26863_039；answer 补回「10 厘米」；补解析'),
 1293412: (u'题干整句被切成 13 张行内公式图（E / ABCD / AD / BCDE / BE / C / C′ / D / D′ / C′D′ / AB＝10 / BC＝8 / 配图），'
           u'文字与图各自都对，但全句没有一个可读字符、图又各自顶成大字号。'
           u'（第一版误把「AD 边上」「BC＝8，则 AE＝」读成「CD 边上」「AE＝5」，已回正；'
           u'以 B(10,0)、A(0,0)、D(0,8)、E(0,5) 建系复核，折轴 BE 下 A 恰落在 C′D′ 上，答案 5 成立）',
           u'整题文本化，按原卷写作 AD 边上、AB＝10、BC＝8、则 AE＝；只留配图 p27696_070'),
 1271458: (u'选项 A/C 是分式图（9/2、11/2，竖分数 85×260、123×260），B/D 是纯文字（3、4），'
           u'一组选项两种形态；D 尾部还粘了板块标题乱码「地 城类型05 折叠问题求面积」',
           u'四个选项统一文本化 9/2、3、11/2、4，删尾部乱码；images 去掉 301/302 两张分式图'),
}

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = []
    for qid in (1285118, 1293412, 1271458):
        b = c.execute('select id,resource_id,seq,stem,options,answer from _qimg3_bak where id=?', (qid,)).fetchone()
        n = c.execute('select id,resource_id,seq,stem,options,answer from questions where id=?', (qid,)).fetchone()
        cause, act = NOTE[qid]
        rows.append([qid, b[1], b[2], act, cause,
                     (b[3] or '').replace('\n', ' ⏎ '), (n[3] or '').replace('\n', ' ⏎ '),
                     (b[4] or '')[:200], (n[4] or '')[:200],
                     b[5] or '', n[5] or ''])

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题号', '卷ID', '题序', '处置', '病因', '修复前题干', '修复后题干',
                '修复前选项', '修复后选项', '修复前答案', '修复后答案'])
    w.writerows(rows)
print('台账 %d 行 → %s' % (len(rows), OUT))

RULE = u'''

### 157.6 订正与教训（同日）

第一版把 #1293412 读错了：「长方形 ABCD 中 **AD** 边上一点」被写成「**CD** 边上」，
「AB＝10，**BC＝8**，则 **AE**＝」被写成「AB＝10，**AE＝5**，则 ____」。
原因是 13 张公式图只拼成图卡目视，没有逐张按顺序对位，凭首字猜了内容。

**做法订正**：docx 公式图文本化前，必须把每张图的**文件名与内容按题干顺序一一列表**（用 `_code3_card.py`
这种联系表，带文件名+尺寸），逐格对位确认后再写 stem。不可凭单字母图的首字猜。

复核方法：#1293412 用坐标验证 —— B(10,0)、A(0,0)、D(0,8)、E(0,5)（AE=5、AD=8、AB=10、BC=8），
折轴 BE 下算得 D′(-2.4,3.2)、C′(3.6,-4.8)，直线 C′D′ 为 y＝-4/3·x，恰过原点 A，
说明「A 在 C′D′ 上」这一条件与 AE=5 自洽，答案 5 成立。

### 157.7 顺带清掉的 `##` 答案族（可判据，已批）

`answer like '#%'` 全库 **570 题**，形态全部是 `##` 打头：

| 形态 | 规模 | 处置 | 备份 |
|---|---|---|---|
| `##` 后还有数字（`##0.25`、`##7.5`、`##5：3`、`#1.125`、`##2 5`、`##2.4`） | **269** | 只剥前缀，值一个不改 | `_qhash_bak` 265 + `_qhash2_bak` 补 4 |
| 整条只有 `##`（含 `## 度` 9、`## ##` 3、`## ## ##` 1、`## 厘米` 1、`##小于` 1、`##\\n学` 1） | **305** | `answer=''` + `has_answer=0`，走「灰显待补答案」 | `_qhash2_bak` 305 |

落库后 `answer like '#%'` **归零**。池量不变（709,986）。

**根因**：docx 答案段里的 Markdown 二级标题符 `##` 被一并带进 `answer`；`##` 后面的数字被 OMML 吞掉时
就只剩 `##`（#1285118 的「10 厘米」→「## 厘米」即此形态）。

**另一族未批**：`answer like '%#%'`（`#` 在中间）**864 题**，形态如
`①. 三##3 ②. 白 ③. 6##六`、`2:1##2`、`8.260##8.261##8.259`、`AB＝9，AD＝12##…`。
`##` 在这里当「同一答案的另一种写法」或「换行丢失」用，语义不唯一，**未批**。
'''
p = r'E:\jin\netclass\解析规则.md'
with open(p, 'a', encoding='utf-8') as f:
    f.write(RULE)
n = sum(1 for _ in open(p, encoding='utf-8'))
print('规则已写，新总行数', n)
