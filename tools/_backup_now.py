import os, sqlite3, time
src=r'E:\jin\netclass\data\app.db'
outdir=r'E:\jin\backup'
os.makedirs(outdir, exist_ok=True)
dst=os.path.join(outdir,'app_20261203.db')
t=time.time()
s=sqlite3.connect(src); d=sqlite3.connect(dst)
with d:
    s.backup(d)
d.close(); s.close()
print('热备完成 %.1fs，大小 %.2f GB' % (time.time()-t, os.path.getsize(dst)/2**30))

c=sqlite3.connect(dst)
print('完整性检查:', c.execute('PRAGMA integrity_check').fetchone()[0])
for t_ in ('questions','resources','redeem_codes','make_batches','make_papers','users'):
    try:
        print('  %-14s %d' % (t_, c.execute('select count(*) from %s' % t_).fetchone()[0]))
    except Exception as e:
        print('  %-14s 读取失败 %s' % (t_, e))
c.close()
