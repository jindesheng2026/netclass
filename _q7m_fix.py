# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_q7mf_bak'

NEW = {}
NEW[1955499] = dict(
    stem=u'下列说法错误的是（　　）',
    options=json.dumps([u'9的平方根是-3和3', u'√3是3的一个平方根', u'-1的立方根是-1',
                        u'-3是√((-3)^(2))的平方根'], ensure_ascii=False),
    answer=u'D',
    analysis=u'本题主要考查了立方根，平方根，熟知二者的定义是解题的关键．根据平方根，立方根的定义逐一判断即可．\n'
             u'解：A、9的平方根是-3和3，故原说法正确，不符合题意；\n'
             u'B、√3是3的一个平方根，故原说法正确，不符合题意；\n'
             u'C、-1的立方根是-1，故原说法正确，不符合题意；\n'
             u'D、√((-3)^(2))＝3，3的平方根是±√3，故原说法错误，符合题意．\n'
             u'故选：D．')

NEW[2116556] = dict(
    options=None,  # 单独处理
)

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')

    # --- #1955499 ---
    o = c.execute('select stem,options,answer,analysis from questions where id=1955499').fetchone()
    print('=' * 74); print('#1955499')
    print('  旧 stem :', (o[0] or '').replace('\n', ' ⏎ ')[:110])
    print('  新 stem :', NEW[1955499]['stem'])
    print('  旧 opts :', (o[1] or '')[:60])
    print('  新 opts :', NEW[1955499]['options'])

    # --- #2116556：D 项从【思路点拨】截断，整段搬进 analysis ---
    o2 = c.execute('select options,analysis from questions where id=2116556').fetchone()
    op = json.loads(o2[0] or '[]')
    print('\n#2116556')
    d = op[3]
    pos = d.find(u'【思路点拨】')
    print('  D 项长', len(d), '【思路点拨】位置', pos)
    cut = d[:pos].rstrip()
    moved = d[pos:].strip()
    op2 = op[:3] + [cut]
    newanl = (o2[1] or '').strip()
    newanl = (newanl + '\n' + moved).strip() if newanl else moved
    print('  新 D 项:', repr(cut))
    print('  搬进解析:', moved[:80].replace('\n', ' '), '… 共', len(moved), '字')
    n6 = dict(options=json.dumps(op2, ensure_ascii=False), analysis=newanl)

    # --- #1784928：题干只剩板块标题 → 出池 ---
    o3 = c.execute('select stem,analysis,pickable from questions where id=1784928').fetchone()
    print('\n#1784928')
    print('  stem:', repr((o3[0] or '')[:80]))
    print('  analysis 前 60:', (o3[1] or '')[:60].replace('\n', ' '))

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for qid in (1955499, 2116556, 1784928):
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
        c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',
                  (NEW[1955499]['stem'], NEW[1955499]['options'], NEW[1955499]['answer'], NEW[1955499]['analysis'], 1955499))
        c.execute('update questions set options=?,analysis=? where id=?', (n6['options'], n6['analysis'], 2116556))
        c.execute('update questions set pickable=0, txt_bad=1, txt_reason=? where id=?',
                  (u'题干只剩板块标题，正文与选项全丢', 1784928))
        c.commit()
        print('\n[apply] 修 2 题、出池 1 题，备份', BAK)
        print('池量:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    else:
        print('\n[dry]')
