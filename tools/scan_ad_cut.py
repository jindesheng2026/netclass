# -*- coding: utf-8 -*-
r"""scan_ad_cut.py —— 题干/答案/解析尾部混入组卷站广告（定位式，可截断）

形态（#1287778，卷 27180 深圳八上期末原卷）：
  …（3）求直线AB与y轴交点的坐标．
  【IMG:p27180_105.png】
  22 【IMG:p27180_106.png】            ← 下一题也粘进来了
  本试卷的题干、答案和解析均由（http://zujuan.xkw.com）专业教师团队编校出品。
  登录可对本试卷进行单题组卷…微信关注，了解更多组卷技能…钱老师 曹老师

处置：从最早的广告标记处截断；截断后若尾部仍粘着下一题，再在题号处截断（只在 >60 字处才切，防止误伤正文）。
默认 dry-run。
"""
import sqlite3, re, sys, csv
from collections import Counter

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\混入广告_20261205.csv'
APPLY = '--apply' in sys.argv

AD = [
    'zujuan.xkw.com', 'jyeoo.com', 'zxxk.com', '21cnjy.com',
    '组卷网', '学科网', '菁优网', '二一教育',
    '本试卷的题干', '专业教师团队编校出品', '登录可对本试卷',
    '微信关注，了解更多组卷技能', '长期征集全国最新统考试卷',
    '是旗下智能题库', '拥有小初高全学科超千万精品试题', '钱老师 曹老师',
]
NEXT = re.compile(r'\n[ \t]*[0-9]{1,3}[ \t、．.]+(?=【IMG|如图|已知|在[△R]|若|某)')


def adpos(s):
    s = s or ''
    ps = [s.find(k) for k in AD if s.find(k) >= 0]
    return min(ps) if ps else -1


c = sqlite3.connect(DB, timeout=300)
c.row_factory = sqlite3.Row
rows = c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis,r.subject "
                 "from questions q join resources r on r.id=q.resource_id "
                 "where q.pickable=1").fetchall()

hit = []
for r in rows:
    h = {}
    for f in ('stem', 'answer', 'analysis'):
        p = adpos(r[f])
        if p >= 0:
            h[f] = p
    if h:
        hit.append((r, h))

print('含广告 %d 题 / %d 卷' % (len(hit), len(set(x[0]['resource_id'] for x in hit))))
print('科目', Counter(x[0]['subject'] for x in hit).most_common())
print('命中字段', Counter(f for _, h in hit for f in h).most_common())
for r, h in hit[:10]:
    f = list(h)[0]
    p = h[f]
    print('  #%d 卷%d [%s]%d | …%r' % (r['id'], r['resource_id'], f, p,
                                       (r[f] or '')[max(0, p - 20):p + 34].replace('\n', '⏎')))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['题id', '卷id', 'seq', '科目', '命中字段', '广告起点', '广告原文'])
    for r, h in hit:
        f = list(h)[0]
        w.writerow([r['id'], r['resource_id'], r['seq'], r['subject'], '/'.join(h), h[f],
                    (r[f] or '')[h[f]:h[f] + 240].replace('\n', ' / ')])
print('清单 ->', OUT)

if APPLY:
    n = 0
    for r, h in hit:
        sets, vals = [], []
        for f, p in h.items():
            new = (r[f] or '')[:p].rstrip()
            m = NEXT.search(new)
            if m and m.start() > 60:
                new = new[:m.start()].rstrip()
            if new and new != r[f]:
                sets.append('%s=?' % f)
                vals.append(new)
        if sets:
            n += c.execute('update questions set %s where id=?' % ','.join(sets),
                           vals + [r['id']]).rowcount
    c.commit()
    print('已截断 %d 题' % n)
    print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('有效可出卷', c.execute('select count(*) from questions where pickable=1 and has_answer=1').fetchone()[0])
    r = c.execute('select stem from questions where id=1287778').fetchone()
    print('--- #1287778 截断后 ---')
    print(r[0])
else:
    print('dry-run。加 --apply 执行。')
c.close()

