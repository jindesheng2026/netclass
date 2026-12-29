# -*- coding: utf-8 -*-
p=r'E:\jin\netclass\data\export\_q3pre.html'
s=open(p,encoding='utf-8').read()
s=s.replace(u'答案「5\u23ce3」→ <b>3/5</b>', u'答案 5/3 → <b>3/5</b>')
s=s.replace(u'\u23ce', u'<br>')
open(p,'w',encoding='utf-8').write(s)
print('ok')
