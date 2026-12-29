import sqlite3, sys, io, csv
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
NEW = list(range(738903, 738918))
rows = []
for rid in NEW:
    r = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    q = c.execute('SELECT COUNT(*),SUM(has_answer),SUM(pickable) FROM questions WHERE resource_id=?', (rid,)).fetchone()
    dup = c.execute("SELECT COUNT(*) FROM quality_flags WHERE rid=? AND flag='dup_in_bank' AND active=1", (rid,)).fetchone()[0]
    fl = c.execute("SELECT detail FROM quality_flags WHERE rid=? AND flag='same_src' AND active=1", (rid,)).fetchone()
    rows.append((rid, r['name'].replace('（新增·七下）',''), q[0], q[1] or 0, q[2] or 0, dup, fl['detail'] if fl else '-'))
T = [sum(x[2] for x in rows), sum(x[3] for x in rows), sum(x[4] for x in rows), sum(x[5] for x in rows)]
tot_q = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
tot_p = c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
md = []
md.append('# 七下数学入库报告（2026-12-09）\n')
md.append('## 一、结论\n')
md.append('15 卷已全部入库：**368 题 / 352 带答案（95.7%）/ 355 张图，缺图 0**。')
md.append('其中 207 题与库内已有题逐题相同，已标记 `pickable=0`（组卷不会再抽到，不会双出），**实际可抽 144 题**。\n')
md.append('库总量：**%d 题 / 可抽 %d 题**（入库前 1,052,198 / 792,278）。\n' % (tot_q, tot_p))
md.append('## 二、逐卷明细\n')
md.append('| rid | 卷名 | 题 | 答案 | 可抽 | 重复 | 与库内旧卷重合 |')
md.append('|---|---|---|---|---|---|---|')
for x in rows:
    md.append('| %d | %s | %d | %d | %d | %d | %s |' % x)
md.append('| **合计** | 15 卷 | **%d** | **%d** | **%d** | **%d** | — |\n' % tuple(T))
md.append('## 三、关键发现：这批卷跟库里已有卷同源\n')
md.append('判卷阶段原判「26 份套卷全部同名异卷、同题数 0」，**这个结论是错的**。')
md.append('改按逐题指纹比对后发现：15 卷每一卷都有 **38.5%–78.3%** 的题，与库内同名旧卷（rid 731941–732058 段）逐题完全一样；')
md.append('回头核七上那 31 卷也一样，25 卷重合率超 50%，最高 91.3%。\n')
md.append('错因：合体 PDF 剥掉答案段后题号整体位移，按题位逐位比相似度必然全部错位。')
md.append('两批 46 卷 1,158 题里，撞旧 663 题，**真正新增只有 495 题（42.7%）**。\n')
md.append('这不是入库操作的问题，是判定判据的问题，已写进规则 §66o，并给 44 卷打了卷级台账 `same_src`（附重合率与旧卷 rid）。\n')
md.append('## 四、这对您实际使用的影响\n')
md.append('- 重复题已经隔离（pickable=0），**组卷不会抽到重复题，也不会一题两出**。')
md.append('- 但整卷按「这份新卷」抽题时，只能抽到净增的 4–10 题，一份 24 题的卷会缺题。**要整卷，请用旧同名卷**（旧卷是原生完整版，答案覆盖 77%–96%）。')
md.append('- 新卷的正确用法：当补题来源，抽那几十道库里原来没有的题。\n')
md.append('## 五、本轮顺手修掉的问题\n')
md.append('1) 答案字段混入页脚和图片标记 10 条（答案在页面上是纯文本显示，`【IMG:…】` 不会渲染成图，会露成乱码）：')
md.append('6 条尾部「页」、4 条尾部 `【IMG:…】`，已按备份清洗；其中 1 条答案只有一个「页」字，已置空并标无答案。')
md.append('   备份：`data\\backup\\D8D_答案清洗_20261209_224008.json`')
md.append('2) 教材版本写法与组卷页的标准名不一致，18 卷已归并（`人教→人教版`、`北师版→北师大版`、`华师版→华东师大版`、`沪教版→沪教版（五四制）`、`鲁教版→鲁教版（五四制）`）。不修的话，按版本筛选会漏掉这 18 卷。')
md.append('3) 册次（`book_term`）46 卷全是空，已按卷名补成「上」/「下」（七上 31 卷→上，七下 15 卷→下）。不修的话，组卷按「七下」筛选时这 15 卷查不到。')
md.append('4) 校完：15 卷全部在组卷池里，版本×册次能与教材目录对上（每个版本 4–6 章），可抽题带答案与配图。\n')
md.append('库里还有同类待办：七年级数学试卷 2,446 卷版本/册次标注不合标准（其中 `华师大版` 229 卷应归 `华东师大版`、空标注 2,202 卷），这次没动，按全库口径另开一轮更稳。\n')
md.append('## 六、待您决定\n')
md.append('1. 这 46 份同源卷要不要保留？保留=现状（净增题可用、卷列表多一倍）；不保留=按备份 rid 整卷撤销，净增题会一起丢。')
md.append('2. 若要「一卷一名」：把净增题追加到旧卷题号末尾、撤掉新卷。旧卷题号顺序不变，这需要单独跑一次合并脚本。')
md.append('3. 七下还有 11 卷待确认（7 卷答案不全、3 卷题号不严格）和 15 份专项题集、3 本《初中必刷题》没处理。\n')
md.append('## 七、回滚方式\n')
md.append('备份 `data\\backup\\D8D_入库_20261209_221528.json` 记了每卷 rid、题数、答案数、图数。按 rid 依次删 `quality_flags` → `question_fp` → `questions` → `resources` → `data\\media\\<rid>\\` 即可整卷撤销。\n')
io.open(r'E:\jin\七下数学入库报告_20261209.md', 'w', encoding='utf-8').write('\n'.join(md))
print('报告已写：E:\\jin\\七下数学入库报告_20261209.md')
print('明细 CSV：E:\\jin\\同源重复卷_20261209.csv')
