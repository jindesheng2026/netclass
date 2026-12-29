# -*- coding: utf-8 -*-
"""把 R07 判据限定在「在池题」：出池题不看学员，不该继续挂在台账上"""
import sqlite3, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(r'E:\jin\netclass\data', 'app.db'))
c.row_factory = sqlite3.Row
r = dict(c.execute("SELECT * FROM issue_registry WHERE code='R07'").fetchone())
print('现 judge_sql:', r['judge_sql'])
print('现 fix_policy:', r['fix_policy'])
print('现 status:', r['status'])
new = r['judge_sql']
if 'pickable' not in new:
    new = new.rstrip().rstrip(';')
    new += ' AND pickable=1'
c.execute("UPDATE issue_registry SET judge_sql=?, status=?, last_scan_at=? WHERE code='R07'",
          (new, '已处置：25 题中 5 题从原卷文本层补回选项入库（#2089549 2089549/2092278/2092289/2111257/2115451），'
                '20 题选项为图或公式图、判为不可自动还原已出池（打 issue_r07_block、留 _r07_bak_20261211 可回滚）；'
                '整卷重解析路径经 19 卷预演确认 0/20 救回，故不采用',
           time.strftime('%Y-%m-%d %H:%M:%S')))
c.commit()
print('新 judge_sql:', new)
print('新状态写完')
