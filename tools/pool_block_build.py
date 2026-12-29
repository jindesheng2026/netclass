# -*- coding: utf-8 -*-
r"""pool_block_build.py —— 建卷级组卷闸名单表，导入 A/B 级公式失效卷

表结构 pool_block(rid, level, reason, added, active, note)
  active=1 生效挡卷；active=0 等于放行（回滚用，不必改代码）
"""
import os, csv, sqlite3, datetime

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
CSV = os.path.join(ROOT, 'data', 'export', '公式失效卷_分级_20261205.csv')
LEVELS = ('A', 'B')

def main():
    c = sqlite3.connect(DB, timeout=120)
    c.execute("""CREATE TABLE IF NOT EXISTS pool_block(
        rid INTEGER PRIMARY KEY,
        level TEXT,
        reason TEXT,
        added TEXT,
        active INTEGER DEFAULT 1,
        note TEXT)""")
    cols = [r[1] for r in c.execute("pragma table_info(pool_block)")]
    if 'active' not in cols:
        c.execute("alter table pool_block add column active integer default 1")
    ts = datetime.date.today().isoformat()
    n = 0
    with open(CSV, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            lv = (r.get('级别') or '').strip()
            if lv not in LEVELS:
                continue
            rid = int(r['卷id'])
            reason = '公式层失效%s级(题干断裂%s 选项塌陷%s 乱插°%s PUA%s%% FFFD%s%%)' % (
                lv, r.get('题干断裂', ''), r.get('选项塌陷', ''), r.get('题干乱插°', ''),
                r.get('PUA%', ''), r.get('FFFD%', ''))
            c.execute("INSERT OR REPLACE INTO pool_block(rid,level,reason,added,active,note) VALUES(?,?,?,?,1,?)",
                      (rid, lv, reason, ts, '重解析/视觉重建成卷后 active=0 即回池'))
            n += 1
    c.commit()
    print('写入 A/B 级 %d 卷；表内共 %d 卷（A %d / B %d）' % (
        n, c.execute("select count(*) from pool_block").fetchone()[0],
        c.execute("select count(*) from pool_block where level='A'").fetchone()[0],
        c.execute("select count(*) from pool_block where level='B'").fetchone()[0]))
    qn = c.execute("""select count(*) from questions q
                      where q.pickable=1 and exists(select 1 from pool_block pb where pb.rid=q.resource_id and pb.active=1)""").fetchone()[0]
    print('将被组卷跳过的池内题: %d 题' % qn)
    c.close()

if __name__ == '__main__':
    main()
