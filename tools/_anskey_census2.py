# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('53640 category:', con.execute('SELECT category FROM resources WHERE id=53640').fetchone()[0])
print('53640 flag 计数:')
for x in con.execute('SELECT flag, COUNT(*) c FROM quality_flags WHERE rid=53640 GROUP BY flag ORDER BY c DESC'):
    print('   %-18s %d' % (x['flag'], x['c']))
print('\ncategory 全库取值:')
for x in con.execute('SELECT category, COUNT(*) c FROM resources GROUP BY category ORDER BY c DESC LIMIT 10'):
    print('   %-14r %d' % (x['category'], x['c']))
print('\nans_paper 81 卷里，parse_status:')
for x in con.execute("""SELECT r.parse_status, COUNT(*) c FROM
                        (SELECT DISTINCT rid FROM quality_flags WHERE flag='ans_paper' AND active=1) f
                        LEFT JOIN resources r ON r.id=f.rid GROUP BY r.parse_status"""):
    print('   %-12r %d' % (x['parse_status'], x['c']))
