# -*- coding: utf-8 -*-
import sqlite3, json, time, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
r = c.execute("select * from questions where id=899463").fetchone()
if not r:
    print("!! 不存在"); raise SystemExit
d = dict(r)
print("#%s 卷%s seq%s %s" % (d['id'], d['resource_id'], d['seq'], d['qtype']))
print("stem:", (d['stem'] or '')[:200])
print("images:", d['images'])
print("pickable=%s cond_bad=%s has_answer=%s" % (d['pickable'], d['cond_bad'], d['has_answer']))
stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(r"E:\jin\netclass\data\backup", "_del_q899463_%s.json" % stamp)
open(bak, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print("备份 ->", bak)
c.execute("delete from questions where id=899463")
c.commit()
n, = c.execute("select count(*) from questions where id=899463").fetchone()
left, = c.execute("select count(*) from questions where resource_id=?", (d['resource_id'],)).fetchone()
print("删除完成，剩余该题 %d，卷 %s 现余 %d 题" % (n, d['resource_id'], left))
c.close()
