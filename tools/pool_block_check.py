# -*- coding: utf-8 -*-
r"""pool_block_check.py —— 核实 A 级卷在池内的真实分布，判断卷级闸有无收益"""
import os, sqlite3
DB = os.path.join(r'E:\jin\netclass', 'data', 'app.db')

def main():
    c = sqlite3.connect(DB, timeout=120)
    q = c.execute
    print('== A级 245 卷（pool_block）现状 ==')
    print('  卷数        :', q("select count(*) from pool_block").fetchone()[0])
    print('  总题数      :', q("select count(*) from questions where resource_id in (select rid from pool_block)").fetchone()[0])
    print('  pickable=1  :', q("select count(*) from questions where pickable=1 and resource_id in (select rid from pool_block)").fetchone()[0])
    print('  卷 internal_only=1 :', q("select count(*) from resources where internal_only=1 and id in (select rid from pool_block)").fetchone()[0])
    print('  卷 dup_of 非空     :', q("select count(*) from resources where coalesce(trim(dup_of),'')<>'' and id in (select rid from pool_block)").fetchone()[0])
    print()
    print('== 关键卷核查 ==')
    for rid in (731120, 732244, 737721, 738324, 730190):
        r = q("select id,name,quality,parse_status,question_count,internal_only,dup_of from resources where id=?", (rid,)).fetchone()
        if not r:
            print('  %d 不存在' % rid); continue
        pq = q("select count(*), sum(pickable) from questions where resource_id=?", (rid,)).fetchone()
        lv = q("select level from pool_block where rid=?", (rid,)).fetchone()
        print('  卷%-7d 题%4d 池内%4d  quality=%-4s internal_only=%s dup=%s 闸=%s  %s' %
              (rid, pq[0] or 0, pq[1] or 0, r[2], r[5], (r[6] or '')[:8], lv[0] if lv else '-', (r[1] or '')[:26]))
    print()
    print('== 池内 808,348 题的卷来源（按分级）==')
    for lv in ('A', 'B', 'C'):
        n = q("""select count(*) from questions q join resources r on r.id=q.resource_id
                 where q.pickable=1 and r.id in
                   (select 卷id from read_csv)""") if False else None
    # 用临时表承接 CSV 分级
    import csv
    c.execute("create temp table if not exists lvmap(rid integer primary key, lv text)")
    with open(os.path.join(r'E:\jin\netclass','data','export','公式失效卷_分级_20261205.csv'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            c.execute("insert or replace into temp.lvmap values(?,?)", (int(r['卷id']), r['级别'].strip()))
    print('  分级表卷数:', q("select count(*) from temp.lvmap").fetchone()[0])
    for lv in ('A', 'B', 'C'):
        n = q("""select count(*), count(distinct q.resource_id) from questions q
                 join temp.lvmap m on m.rid=q.resource_id
                 where q.pickable=1 and m.lv=?""", (lv,)).fetchone()
        print('  %s级 池内题 %6d 题 / %4d 卷' % (lv, n[0], n[1]))
    n = q("""select count(*) from questions q where q.pickable=1
             and q.resource_id not in (select rid from temp.lvmap)""").fetchone()[0]
    print('  不在分级表（未判失效）: %d 题' % n)
    print()
    print('== 池内题里仍带坏特征的数量 ==')
    print("  FFFD      :", q("select count(*) from questions where pickable=1 and instr(stem, char(65533))>0").fetchone()[0])
    print("  '- + -'   :", q("select count(*) from questions where pickable=1 and instr(stem,'- + -')>0").fetchone()[0])
    print("  既有FFFD又'- + -':", q("select count(*) from questions where pickable=1 and instr(stem, char(65533))>0 and instr(stem,'- + -')>0").fetchone()[0])
    c.close()

if __name__ == '__main__':
    main()
