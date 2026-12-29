# -*- coding: utf-8 -*-
r"""fix_stem_ans.py —— 题干里混进解析块 / 分节标题

两类：
  A 解析标记：题干中段（非开头 12 字）出现【答案】【分析】【详解】【解答】【点睛】【点评】
  B 分节标题：整行是「一、选择题」「三、解答题」「本大题共N小题，每小题M分」这类
处置：在第一个标记/标题行处截断，保留前面正文。
  截断后 >=10 字 -> 写回；<10 字 -> 出池（剩下的不是题干）
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\题干混入解析块_20261205.csv'
APPLY = '--apply' in sys.argv

MARK = re.compile(r'【(?:答案|分析|详解|解答|点睛|点评)】')
SEC = re.compile(
    r'^\s*(?:[一二三四五六七八九十]+\s*[、.．]\s*)?'
    r'(?:单项?选择题|多项?选择题|双项选择题|选择题|填空题|解答题|计算题|'
    r'作图题|实验题|简答题|判断题|综合题)\s*[:：]'
    r'|^\s*.{0,12}本大题共\s*\d+\s*小题'
)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

hitA, hitB = [], []
for r in c.execute('select id,resource_id,seq,qtype,stem from questions where pickable=1'):
    s = r['stem'] or ''
    # A：解析标记
    m = MARK.search(s)
    if m and m.start() >= 12:
        hitA.append((r, m.start()))
        continue
    # B：分节标题（按行找，必须独占一行或位于段首）
    pos = None
    off = 0
    for ln in s.split('\n'):
        if SEC.match(ln):
            pos = off
            break
        off += len(ln) + 1
    if pos is not None and pos > 0:
        hitB.append((r, pos))

SOLE = re.compile(
    r'故选|故答案为|故本题选|解析|句意|推理判断题|【分析】|【详解】|【解答】|'
    r'答案\s*[:：]|本题考查|分析题|解答如下'
)

GOOD = re.compile(
    r'[（(]\s*[)）]|_{2,}|如图|求|画出|计算|下列|正确的是|错误的是|多少|'
    r'已知|选择|判断|填|解方程|证明|化简|比较'
)

print('A 中段夹解析标记：%d 题' % len(hitA))
print('B 混入分节标题：%d 题' % len(hitB))
allhit = hitA + hitB
keep, drop = [], []
for r, pos in allhit:
    head = (r['stem'] or '')[:pos].strip()
    # 截断后要么像题干，要么出池；含糊的一律出池，不让解析冒充题干
    ok = (len(re.sub(r'\s+', '', head)) >= 10
          and not SOLE.search(head)
          and GOOD.search(head))
    (keep if ok else drop).append((r, pos, head))
print('  截断后保留：%d 题；截断后过短出池：%d 题' % (len(keep), len(drop)))
for r, pos, head in (keep[:4] + drop[:2]):
    print('  #%d 卷%d -> %r' % (r['id'], r['resource_id'], head[:70]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '类型', '截断位置', '保留后题干'])
    for r, pos in hitA:
        w.writerow([r['id'], r['resource_id'], r['seq'], 'A解析标记', pos, (r['stem'] or '')[:pos].strip()[:120]])
    for r, pos in hitB:
        w.writerow([r['id'], r['resource_id'], r['seq'], 'B分节标题', pos, (r['stem'] or '')[:pos].strip()[:120]])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run，未改动。加 --apply 执行。')
    c.close()
    sys.exit()

n = 0
for r, pos, head in keep:
    c.execute('update questions set stem=? where id=?', (head, r['id'])); n += 1
for r, pos, head in drop:
    c.execute('update questions set pickable=0 where id=?', (r['id'],)); n += 1
c.commit()
print('已处理 %d 题（改写 %d / 出池 %d）' % (n, len(keep), len(drop)))
c.close()
