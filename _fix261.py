# -*- coding: utf-8 -*-
p=r'E:\jin\netclass\app.py'
s=open(p,encoding='utf-8').read()
old=u"CARET_SUP_RE = re.compile(r'^\\\\(([^()]{1,40})\\\\)')"
new=u"CARET_SUP_RE = re.compile(r'^\\(([^()]{1,40})\\)')"
assert old in s, 'anchor miss'
s=s.replace(old,new,1)
open(p,'w',encoding='utf-8').write(s)
print('fixed')
