# -*- coding: utf-8 -*-
r"""tail_738216.py —— 看 #1959158 + 卷 730995 的「瑾言」残留结构"""
import sqlite3, json
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

r = c.execute("select * from questions where id=1959158").fetchone()
print('=' * 60)
print('#1959158 seq%d qtype=%s pk=%s opts_bad=%s cond_bad=%s %s'
      % (r['seq'], r['qtype'], r['pickable'], r['opts_bad'], r['cond_bad'], r['cond_reason']))
print('--- stem ---'); print(r['stem'])
print('--- options ---'); print(r['options'])
print('--- answer ---'); print(r['answer'])
print('--- analysis(400) ---'); print((r['analysis'] or '')[:400])
print('--- images ---', r['images'])

print('\n' + '=' * 60)
print('卷 730995 概况')
row = c.execute("select id,name,grade,subject,question_count,quality,path from resources where id=730995").fetchone()
print(dict(row) if row else '无此卷')
print('总题数:', c.execute("select count(*) from questions where resource_id=730995").fetchone()[0])
print('含瑾言:', c.execute("select count(*) from questions where resource_id=730995 and (stem like '%瑾言%' or options like '%瑾言%' or analysis like '%瑾言%')").fetchone()[0])
print('pickable:', c.execute("select count(*) from questions where resource_id=730995 and pickable=1").fetchone()[0])
print('pool_block:', c.execute("select rid,level,active from pool_block where rid=730995").fetchall())

print('\n--- 一题完整样本 ---')
q = c.execute("select id,seq,stem,options,analysis from questions where resource_id=730995 and stem like '%瑾言%' limit 1").fetchone()
print('#%d seq%d' % (q['id'], q['seq']))
print('STEM:'); print(repr(q['stem'][:600]))
print('OPTS:'); print(q['options'][:300])
print('ANA:'); print(repr((q['analysis'] or '')[:600]))
c.close()
