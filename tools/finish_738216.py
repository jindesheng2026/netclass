# -*- coding: utf-8 -*-
r"""finish_738216.py —— ① 补 #1959158 解析下标并回池；② 4 卷瑾言专项卷入闸"""
import sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
import app, pick_rules

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)

print('=== 1. #1959158 解析下标 ===')
before = c.execute("select analysis from questions where id=1959158").fetchone()[0]
print('  修前含 AC₁:', 'AC₁' in before, '| 含 ∠C₂:', '∠C₂' in before)
c.execute("update questions set analysis=replace(replace(analysis,'AC₁','AC'),'∠C₂','∠C') where id=1959158")
c.execute("update questions set pickable=1, opts_bad=0, cond_bad=0, cond_reason=NULL where id=1959158")
c.commit()
after = c.execute("select analysis,pickable from questions where id=1959158").fetchone()
print('  修后含 AC₁:', 'AC₁' in after[0], '| pickable:', after[1])

print('\n=== 2. 瑾言 4 卷入闸（B 级：广告页脚逐字重复）===')
kws = ('%瑾言%',)
rids = [r[0] for r in c.execute(
    "select distinct resource_id from questions where stem like ? or options like ? or analysis like ?",
    (kws[0],)*3)]
print('  涉及卷:', rids)
for rid in rids:
    nm = c.execute("select name from resources where id=?", (rid,)).fetchone()
    exist = c.execute("select rid,active from pool_block where rid=?", (rid,)).fetchone()
    if exist:
        c.execute("update pool_block set active=1 where rid=?", (rid,))
        print('  卷%-8d 已在闸内，置 active=1  %s' % (rid, nm[0][:40]))
    else:
        c.execute("insert into pool_block(rid,level,reason,added,active,note) values(?,?,?,?,1,?)",
                  (rid, 'B', '广告页脚逐字重复', '2026-12-05', '瑾言教育资料库页脚加字间距，正文重复'))
        print('  卷%-8d 新入闸 B 级  %s' % (rid, nm[0][:40]))
c.commit()

print('\n=== 3. 验证 ===')
gcond, gargs = app.grade_cond('八年级')
base = [gcond or '1=0', "r.subject=?", "q.has_answer=1", "r.dup_of IS NULL",
        "q.stem NOT LIKE '（题干缺失%'", "(r.quality>=45 OR r.quality IS NULL)"] + app.junk_where()
w = ' and '.join(base)

n = c.execute("select count(*) from questions q join resources r on q.resource_id=r.id where " + w
              + " and q.resource_id=738216", tuple(gargs + ['数学'])).fetchone()[0]
print('  738216 八年级数学可用题:', n, '/ 25')

for rid in rids:
    nm = c.execute("select name,grade,subject from resources where id=?", (rid,)).fetchone()
    g2, a2 = app.grade_cond(nm[1])
    w2 = ' and '.join([g2 or '1=0', "r.subject=?", "q.has_answer=1", "r.dup_of IS NULL",
                       "q.stem NOT LIKE '（题干缺失%'", "(r.quality>=45 OR r.quality IS NULL)"] + app.junk_where())
    k = c.execute("select count(*) from questions q join resources r on q.resource_id=r.id where " + w2
                  + " and q.resource_id=?", tuple(a2 + [nm[2], rid])).fetchone()[0]
    print('  卷%-8d %-6s %s 可用题: %d' % (rid, nm[1], nm[2], k))

print('\n=== 4. 池子总量 ===')
print('  pickable=1 全库:', c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('  pool_block active=1 卷数:', c.execute("select count(*) from pool_block where active=1").fetchone()[0])
c.close()
