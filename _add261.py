# -*- coding: utf-8 -*-
p=r'E:\jin\netclass\app.py'
s=open(p,encoding='utf-8').read()
anchor=u"    return SUB_RUN_RE.sub(lambda m: '<sub>%s</sub>' % ''.join(SUBDIG_MAP[ord(c)] for c in m.group()), s)"
add=anchor+u'''


# D261 多字符指数：库里写成 ^(2019)、^(|5﹣n|)，渲染转 <sup>
CARET_SUP_RE = re.compile(r'^\\(([^()]{1,40})\\)')


def _caret_sup(s):
    if not s:
        return s
    return CARET_SUP_RE.sub(lambda m: '<sup>%s</sup>' % m.group(1), s)'''
assert anchor in s
s=s.replace(anchor,add,1)
s=s.replace(u"    s = _subtags(s)\n", u"    s = _subtags(s)\n    s = _caret_sup(s)   # D261\n",1)
open(p,'w',encoding='utf-8').write(s)
print('ok')
