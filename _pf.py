import re
p=r'E:\jin\netclass\_qedge_dry.py'
s=open(p,encoding='utf-8').read()
s=s.replace('串(', 'is_mix(')
s=s.replace("print('    仍串 seq=%s: %s' % (q.get('seq'), (q.get('stem') or '').replace('\\n', ' / ')[:90])",
            "print('    仍串 seq=%s: %s' % (q.get('seq'), (q.get('stem') or '').replace('\\n', ' / ')[:90]))")
open(p,'w',encoding='utf-8').write(s)
print('fixed')
