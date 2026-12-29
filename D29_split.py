# -*- coding: utf-8 -*-
import re
V='[kbxyazn]'
L2=re.compile(r'[−–﹣]?[0-9.]*'+V+r'[+\-−﹣][0-9.]*'+V)
L1=re.compile(V)
# 下一个左端起点：二元式= 或 单变量=
NEXT=re.compile(r'[−–﹣]?[0-9.]*'+V+r'[+\-−﹣][0-9.]*'+V+r'=|'+V+r'=')

def split_eq(seg):
    units=[]; pos=0; n=len(seg)
    while pos<n:
        m=L2.match(seg,pos) or L1.match(seg,pos)
        if not m: return None
        left=m.group(0)
        eq=seg.find('=',m.end())
        if eq<0: return None
        # 找下一个左端起点
        nxt=NEXT.search(seg,eq+1)
        if not nxt:
            right=seg[eq+1:]
            units.append(left+'='+right); break
        right=seg[eq+1:nxt.start()]
        units.append(left+'='+right)
        pos=nxt.start()
    return '；'.join(units)

truth=[
 ('−4k+b=03k+b=5','−4k+b=0；3k+b=5'),
 ('4k+b=02k+b=2','4k+b=0；2k+b=2'),
 ('−3k+b=0b=4','−3k+b=0；b=4'),
 ('10k+b=5.220k+b=6.2','10k+b=5.2；20k+b=6.2'),
 ('3k+b=56k+b=3','3k+b=5；6k+b=3'),
 ('2k+b=124k+b=10','2k+b=12；4k+b=10'),
 ('b=145k+b=9','b=14；5k+b=9'),
 ('k+b=3203k+b=360','k+b=320；3k+b=360'),
 ('b=2010k+b=40','b=20；10k+b=40'),
 ('x+y=5kx−y=9k','x+y=5k；x−y=9k'),
 ('3a=5b2b+a=2a+3','3a=5b；2b+a=2a+3'),
 ('5x+3y=38y=x+2','5x+3y=38；y=x+2'),
]
ok=0
for src,exp in truth:
    got=split_eq(src)
    good=got==exp
    ok+=good
    print(('OK ' if good else 'XX '),f'({src})')
    print('     得',f'({got})')
    if not good: print('     真',f'({exp})')
print(f'\n真值吻合 {ok}/{len(truth)}')
