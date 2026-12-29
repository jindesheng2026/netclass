# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
print("=== 现有 kp 取值 Top20")
for r in con.execute("select coalesce(nullif(trim(kp),''),'（空）') k, count(*) c from questions where resource_id in (select id from resources where subject='数学') group by k order by c desc limit 20"):
    print("  %-22s %6d" % (r['k'][:22], r['c']))
print("\n=== 数学 unit 取值 Top30")
for r in con.execute("select coalesce(nullif(trim(unit),''),'（空）') u, count(*) c from resources where subject='数学' group by u order by c desc limit 30"):
    print("  %-34s %5d" % (r['u'][:34], r['c']))
print("\n=== 按卷分类看 unit 空置率")
for r in con.execute("""select coalesce(category,'未标') c, count(*) n,
   sum(case when coalesce(trim(unit),'')='' then 1 else 0 end) empty_u
   from resources where subject='数学' group by c order by n desc"""):
    print("  %-8s 卷 %5d ｜ unit 空 %5d (%.0f%%)" % (r['c'], r['n'], r['empty_u'], 100.0*r['empty_u']/r['n']))
con.close()
