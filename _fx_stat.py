# -*- coding: utf-8 -*-
u"""统计题干里的公式残缺形态：PUA 私用字符 / 行尾 IMG 扎堆"""
import sys, sqlite3, re, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=180); c.row_factory = sqlite3.Row
PUA = re.compile(u'[\ue000-\uf8ff\uf000-\uf0ff]')
rows = c.execute("""SELECT q.id,q.resource_id,q.stem FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级') AND q.pickable=1""")
n = pua = tail = 0
pua_rids = set()
tail_rids = set()
for x in rows:
    n += 1
    s = x['stem'] or u''
    if PUA.search(s):
        pua += 1
        pua_rids.add(x['resource_id'])
    # 末尾 40 字里超过 2 个 IMG 占位 → 图扎堆行尾
    if len(re.findall(u'【IMG:', s[-40:])) >= 2:
        tail += 1
        tail_rids.add(x['resource_id'])
print(u'在池初中数学题 %d' % n)
print(u'含 PUA 私用字符: %d 题 / %d 卷' % (pua, len(pua_rids)))
print(u'行尾 IMG 扎堆(≥2): %d 题 / %d 卷' % (tail, len(tail_rids)))
