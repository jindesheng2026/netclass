# -*- coding: utf-8 -*-
"""扫库：题干头部粘着上一题的公式碎片（第一个题号前有一段无汉字残片）。"""
import sys, re, sqlite3, csv, random
sys.path.insert(0, r'E:\jin\netclass')
HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'(\\d{1,3})\\s*[．.、]')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

tot = 0; hit = 0; rids = set(); rows = []
cur = conn.execute("select id,resource_id,seq,stem,pickable from questions")
while True:
    batch = cur.fetchmany(20000)
    if not batch:
        break
    for qid, rid, seq, stem, pk in batch:
        tot += 1
        s = (stem or '').lstrip()
        m = QNO.search(s)
        if not m or m.start() == 0:
            continue
        pre = s[:m.start()].strip()
        if not pre or len(pre) > 26 or HAN.search(pre):
            continue
        # 排除正常开头的图标记、单字母、圈数字/顿号枚举
        if pre.startswith(u'【IMG') or pre.startswith(u'【FIG'):
            continue
        if re.match(u'^[①②③④⑤⑥⑦⑧⑨⑩⑪⑫A-Za-z、，,。．·]*$', pre):
            continue
        # 必须像公式残片：√ / 幂 / 分数括号 / 两组数字用空格分隔
        if not (u'√' in pre or u'^' in pre or re.search(u'\\d\\s+\\d', pre)
                or re.search(u'[(（].*[/／].*[)）]', pre)):
            continue
        # 前缀必须像公式残片：含 √ / 括号 / 运算符 / 数字，且不是纯标点
        if not re.search(u'[√（）()0-9+\\-−^\\[\\]xXaAbB/=]', pre):
            continue
        hit += 1
        rids.add(rid)
        if len(rows) < 4000:
            rows.append((qid, rid, seq, pre, s[:120].replace('\n', ' '), pk))

print('总题', tot, '头部粘碎片', hit, '涉卷', len(rids))
random.seed(5)
for x in random.sample(rows, min(10, len(rows))):
    print('  #%d 卷%d s%s 在池%d  前缀=%r' % (x[0], x[1], x[2], x[5], x[3]))
p = r'E:\jin\netclass\data\export\题干头部粘碎片_20261212.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', '前缀残片', '题干前120字', '在池'])
    for x in rows:
        w.writerow(list(x))
print('样例表', len(rows), '->', p)
