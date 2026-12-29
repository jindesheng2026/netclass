# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
print([r[1] for r in c.execute('PRAGMA table_info(issue_registry)')])
c.execute(u"UPDATE issue_registry SET status=? WHERE code='R01'",
          (u'2026-12-11 分档处置：确定性贴回 155 条（A B C + 1 1 1 → A₁B₁C₁）；'
           u'无法文本还原的 551 条出池（在池 307）打 issue_r01_frag，等版面几何重建回补；'
           u'表格数字/误伤保留。闸门 r01_frag 已接入库',))
c.execute(u"UPDATE issue_registry SET status=? WHERE code='R02'",
          (u'2026-12-11 清零在池（处理 441 题：保留本体 200 / 从解析抽回 94 / 清空待补 147 / 单条 1），'
           u'余 354 题为已出池历史题',))
c.commit()
for r in c.execute(u"SELECT code,name,status FROM issue_registry WHERE code IN ('R01','R02')"):
    print(r['code'], r['name'], '→', r['status'][:60])
