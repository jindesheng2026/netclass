# -*- coding: utf-8 -*-
r"""test_qc_apply.py —— 在事务里验证 qc.apply，测完 ROLLBACK，不改库"""
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass\tools')
import qc

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.isolation_level = None
c.execute('BEGIN')
try:
    before = c.execute("select count(*) from pool_block where rid=5207 and coalesce(active,1)=1").fetchone()[0]
    ok, why = qc.apply(c, 5207, 'noanswer')
    after = c.execute("select level,reason,note from pool_block where rid=5207 and coalesce(active,1)=1").fetchone()
    pk = c.execute("select sum(pickable) from questions where resource_id=5207").fetchone()[0]
    print('apply 返回: ok=%s reason=%s' % (ok, why))
    print('  写入前在闸: %d | 写入后: %s' % (before, after))
    print('  题 pickable 合计: %s' % pk)

    # 再测一次「修好后应自动解除」
    ok2, why2 = qc.apply(c, 1112, 'visual')
    print('好卷 1112: ok=%s（应为 True，且不写闸）' % ok2)
finally:
    c.execute('ROLLBACK')
    print('\n已回滚，库未改动')
    print('  5207 现在在闸: %d' % c.execute("select count(*) from pool_block where rid=5207 and coalesce(active,1)=1").fetchone()[0])
    c.close()
