# -*- coding: utf-8 -*-
import sys, csv, re
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,cond_reason,substr(stem,1,70),r.name from _teach3_bak b join questions q on q.id=b.id join resources r on r.id=q.resource_id order by id").fetchall()
    rows2=c.execute("select id,resource_id,seq,substr(stem,1,70),r.name from _teach2_bak b join questions q on q.id=b.id join resources r on r.id=q.resource_id order by id").fetchall()
out=r'E:\jin\netclass\data\export\讲义伪题_出池与修复_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['批次','id','resource_id','seq','题干前70字','卷名'])
    for r in rows: w.writerow([u'批次A出池',r[0],r[1],r[2],(r[4] or '').replace('\n','⏎'),r[5]])
    for r in rows2: w.writerow([u'批次B(含修复3条)',r[0],r[1],r[2],(r[3] or '').replace('\n','⏎'),r[4]])
print('台账',out,'行数',len(rows)+len(rows2))

md=r'E:\jin\netclass\解析规则.md'
add=u"""
---

## §128 「没有题」：讲义/教案的知识点段被切成题（#1902686）

**报单**：#1902686「没有题」。`rid=734805`（第08讲 图形的几何变化（讲练）.pdf），`seq=2`，`solve`。

### 一、病灶

stem 是原卷第 1 页「考情分析」第 2 条：

> 动态思维的考查：随着新课改的推进，图形几何变化的题目越来越注重考查学生的动态思维能力…

这是一段教学说明，不是题。answer `(1)y=8/x；(2)6．` 和 analysis 是另一道真题（菱形 OABC + 反比例函数，C(3,4)，D(4,2)，k=8，平移距离 6）的答案与解析——题干丢了，答案和解析留下了。同卷 seq 1/3/5 同样是「基础知识的考查：」「综合能力的考查：」「培养创新实践能力：」，全部是考情分析/备考建议段。

### 二、全库同族扫描

判据：stem 含讲义骨架词（`【备考建议】/【考情分析】/【命题预测】/【知识拓展】/【方法技巧】/知识导图/核心精讲/真题研析/►题型/分层提分/串知识`），且**不含题号**（`（20xx·…）`）。

命中 49 条，其中 16 条是真题误报（stem 里出现 `方法技巧`「如图」「【新定义】」「（23-24 九年级…）」但本体是真题），实取 **33 条**出池（`_teach3_bak`），38 卷，集中在物理课时讲义（第1~25课 学生版/教师版）与数学讲练。

叠加本轮已知的 23 条（`_teach2_bak`）：`第08讲` 5 条、`第02讲 函数及其图像` 1 条、`第05讲 四边形` 1 条、`第03讲 三角形` 2 条、语文标点讲义 1 条、三视图 1 条、分式同步 2 条等。

**合计出池 56 条，池 710,192 → 710,137。**

### 三、顺带修的三条（不是出池）

| id | 病 | 处置 |
|---|---|---|
| 1795767 | 真题干（天然气灶比热容）尾部并入下一知识点段「独特的比热容值…」 | 从 `➢ 串知识` 处截断，题干收在「…需要多少立方米的天然气？」 |
| 928930 | 题干前半是「防止惯性的实例」知识点段，后半才是 `【即学即练1】…（）`；选项 D 尾部黏了下题 `【即学即练2】下列实例…` | 题干从 `【即学即练1】` 起截取；选项 D 去掉 `【即学即练2】…` 尾巴 |
| 2096628 | 同上（教师版） | 同上 |

928930 的第一版截断把方向做反了（保留知识点段、砍掉真题目），靠 `_teach2_bak` 取原文改回——**截断类操作必须先想清是「保留前缀」还是「保留后缀」，并在备份表里留原文**。

### 四、规律

讲义/教案卷的结构是「知识点段 → 【即学即练】/【例】 → 知识点段 → …」。切题器把每个知识点块也切成了题。判断真伪只看两个特征：

- **有题号**（`（20xx·XX·中考真题）`）或 **有板块标 `【即学即练】【例n】【问题情境】【知识再现】`** → 是题；
- **以 `X：` 开头、通篇陈述、无问号无括号空位** → 是知识点段。

`【知识拓展】【方法技巧】` 这类词在真题干里也会出现（作为题干中的板块标），所以不能只凭骨架词判伪，必须叠加「无题号」。

### 五、未处理

- 讲义卷里还有一种「【例1】题干 + 答案 + 解析」的整段，`seq` 紧邻、题号缺失，未扫。
- 上述误报的 16 条（如 2194954/2194955/2194956 清单09、1856890/2211146 北师7下月考、1900993/1901006 第03讲）确认是真题，保持原状。
"""
with open(md,'a',encoding='utf-8') as f: f.write(add)
print('规则行数',open(md,encoding='utf-8').read().count('\n'))
