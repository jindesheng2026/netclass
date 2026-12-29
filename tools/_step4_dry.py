# -*- coding: utf-8 -*-
"""第4步 dry：题干规则覆盖率与抽样"""
import sqlite3, sys, collections
sys.path.insert(0, r"E:\jin\netclass")
from kp_rules import kp_of
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.stem, r.category, r.stage
  from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(q.kp,'')=''""").fetchall()
print("待补 kp 的数学题：", len(rows))
cnt = collections.Counter(); nomatch = 0
by_cat = collections.Counter(); cat_hit = collections.Counter()
for r in rows:
    k = kp_of(r['stem'])
    if k: cnt[k] += 1; cat_hit[r['category']] += 1
    else: nomatch += 1
    by_cat[r['category']] += 1
hit = sum(cnt.values())
print("可判定：%d (%.1f%%) ｜ 判定不了：%d" % (hit, 100.0*hit/len(rows), nomatch))
print("\n按卷分类的覆盖率：")
for c, n in by_cat.most_common():
    print("  %-8s %7d ｜ 命中 %7d (%.0f%%)" % (c or '未标', n, cat_hit[c], 100.0*cat_hit[c]/n))
print("\n知识点分布：")
for k, n in cnt.most_common(30):
    print("  %-14s %7d" % (k, n))
print("\n--- 抽样 12 条（题干前 60 字 -> kp）")
step = max(1, len(rows)//12)
for r in rows[::step][:12]:
    print("  #%-8s [%s] %s" % (r['id'], kp_of(r['stem']) or '空', (r['stem'] or '')[:60].replace("\n"," ")))
con.close()
