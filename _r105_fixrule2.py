# -*- coding: utf-8 -*-
import io
p=r'E:\jin\netclass\解析规则.md'
s=io.open(p,encoding='utf-8').read()
old="B06 命中 8,858（在池 811）：A 留池 153 / B 回源 655 / 引流 3。在池分布：七年级数学 A76/B544/引流3，九年级数学 A68/B108，八年级数学 A2/B1，九年级物理 A4/B2，八年级物理 A3。"
new="B06 命中 8,901（在池 821）：A 留池 152 / B 回源 650 / 符号待辨 16 / 引流 3。在池分布：七年级数学 A75/B539/符号待辨16/引流3，九年级数学 A68/B108，八年级数学 A2/B1，九年级物理 A4/B2，八年级物理 A3。"
assert old in s
s=s.replace(old,new)
io.open(p,'w',encoding='utf-8').write(s)
print('ok')
