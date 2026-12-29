# -*- coding: utf-8 -*-
"""更新 R06 台账口径说明（处置结论 + 入库复核规则）"""
import os, sys, sqlite3, time
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(r'E:\jin\netclass\data', 'app.db'))
c.execute("UPDATE issue_registry SET fix_policy=?, last_scan_at=? WHERE code='R06'",
          ('定论：题干配图里印着答案/解析（多来自"答案版/全解全析"卷，部分还是相邻题的错配图），'
           '纯文本还原不了、逐张裁图又不保证不误伤，统一出池并打 issue_r06_block（备份 _r06_bak_20261211 可回滚）。'
           '入库侧新增像素级复核：新解析题若题干图命中"成片红字 + 红字位置靠下"判据，只打 issue_r06_suspect（sev=2，不出池），交检查页人工过；'
           '名单类台账已改为只统计在池题，出池/已删的不再计入存量。',
           time.strftime('%Y-%m-%d %H:%M:%S')))
c.commit(); c.close()
print('R06 fix_policy 已更新')
