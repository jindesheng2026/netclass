# -*- coding: utf-8 -*-
"""第3步 探查：无答案但有解析的数学题，解析开头形态分布"""
import sqlite3, collections, re
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.qtype, q.analysis, q.stem from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()
print("无答案有解析的数学题：", len(rows))
head = collections.Counter(); L = collections.Counter()
for r in rows:
    t = re.sub(r'\s+', ' ', (r['analysis'] or '')).strip()
    head[t[:8]] += 1
    n = len(t)
    L['<50' if n<50 else ('50-150' if n<150 else ('150-400' if n<400 else '>=400'))] += 1
print("\n解析长度分布：", dict(L))
print("\n解析开头 8 字 Top30：")
for k, c in head.most_common(30):
    print("  %-14s %6d" % (k, c))
pat = {'答：':0,'故答案为':0,'故答案':0,'原式=':0,'原式＝':0,'解：':0,'∴':0,'答案为':0,'【答案】':0}
for r in rows:
    t = r['analysis'] or ''
    for p in pat:
        if p in t[:200]: pat[p] += 1
print("\n含关键标记（前200字内）：")
for k, v in sorted(pat.items(), key=lambda x:-x[1]):
    print("  %-8s %6d" % (k, v))
con.close()
