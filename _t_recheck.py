import sqlite3
c = sqlite3.connect('data/app.db')
c.execute('PRAGMA busy_timeout=300000')
q = lambda s: c.execute(s).fetchone()[0]
SUP2 = '\u00b2'
SUP3 = '\u00b3'
print('stem 含 _x%s_ 的题   ' % SUP2, q("select count(*) from questions where instr(stem, '_x%s_')>0" % SUP2))
print('stem 含 _x%s_ 的题   ' % SUP3, q("select count(*) from questions where instr(stem, '_x%s_')>0" % SUP3))
print('任何 stem 含 %s/%s ' % (SUP2, SUP3), q("select count(*) from questions where instr(stem,'%s')>0 or instr(stem,'%s')>0" % (SUP2, SUP3)))
print('options 含 _x%s_    ' % SUP2, q("select count(*) from questions where instr(options, '_x%s_')>0" % SUP2))
try:
    print('bak _imgname_sup_bak', q("select count(*) from _imgname_sup_bak"))
except Exception as e:
    print('bak 表缺失', e)
try:
    print('bak _img_cross_bak  ', q("select count(*) from _img_cross_bak"))
except Exception as e:
    print('_img_cross_bak 缺失', e)
print('flag 汇总:')
for r in c.execute("select flag, source, count(*) from quality_flags where active=1 group by flag, source order by 3 desc limit 12"):
    print('   ', r)
# 残留样例
for r in c.execute("select id, substr(stem,1,70) from questions where instr(stem,'%s')>0 limit 6" % SUP2):
    print('   resid', r[0], r[1])
