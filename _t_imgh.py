# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import img_guard as g
MD=r'E:\jin\netclass\data\media'
cases=[
 ('【IMG:p59276_245.设函数g（x）','59276'),
 ('【IMG:p58350_329.~因此','58350'),
 ('【IMG:p18840_p17_1.png，求航母','18840'),
 ('【IMG:p59520_344. 10分若选填','59520'),
 ('【IMG:p18282_454.解得','18282'),
 ('ok【IMG:p18840_p17_1.png】完整不动','18840'),
 ('【IMG:p99999_999.不存在','99999'),
]
for t,rid in cases:
    out,k=g.close_heads(t, MD+r'\\'+rid)
    print(k,'|',t[:32],'->',out[:48])
print()
print('不改完整标记:', g.close_heads(u'【IMG:p1_2.png】', None))
print('无媒体目录时只补扩展名齐全:', g.close_heads(u'【IMG:p1_2.png，后续', None))
