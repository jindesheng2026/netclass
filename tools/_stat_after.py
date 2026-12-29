import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('卡密总数', c.execute('select count(*) from redeem_codes').fetchone()[0])
print('未用', c.execute("select count(*) from redeem_codes where status='unused'").fetchone()[0])
print('生成批次', c.execute('select count(*) from make_batches').fetchone()[0])
print('卷', c.execute('select count(*) from make_papers').fetchone()[0])
print('残留测试前缀', c.execute("select count(*) from redeem_codes where batch like 'TEST%' or batch like 'PROBE%'").fetchone()[0])
