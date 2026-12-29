import py_compile, sys
for f in ('img_guard.py', 'ingest.py'):
    py_compile.compile(r'E:\jin\netclass\%s' % f, doraise=True)
print('compile ok')
sys.path.insert(0, r'E:\jin\netclass')
import img_guard as ig

ok = [dict(stem=u'已知【IMG:a.png】，则【IMG:b.png】=（）')]
s = u'解方程组：'
for i in range(12):
    s += u'【IMG:x%d.png】' % i
pile = [dict(stem=s)]
print('正常题命中(应0):', ig.flag_piles(ok))
print('碎片题命中(应1):', ig.flag_piles(pile), 'nimg=', pile[0].get('_pile'))
print('fix_names:', ig.fix_names(u'【IMG:p9_x\u00b2_2_1.png】'), '|', ig.fix_names(u'p9_x\u00b3_4.png'))
