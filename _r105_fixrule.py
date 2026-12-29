# -*- coding: utf-8 -*-
import io, os
p=r'E:\jin\netclass\解析规则.md'
s=io.open(p,encoding='utf-8').read()
old="""  1. **真缺字**：仅 U+FFFD `�`（替换符）。`Ä` U+00C4 / `Å` U+00C5 是「定义新运算」自定义中缀符号（aÄb、xÅy），**合法占位，不计乱码**；"""
new="""  1. **真缺字**：仅 U+FFFD `�`（替换符）；
  1b. **新运算中缀坏码**：`Ä` U+00C4 / `Å` U+00C5 多为原卷 ⊗/★/* 等自定义符号的 cmap 坏码（aÄb、xÅy），捞出单列「B符号待辨」，**不可批量替换**，须渲染原卷辨真符号后回填；"""
assert old in s, 'old not found'
s=s.replace(old,new)
io.open(p,'w',encoding='utf-8').write(s)
print('replaced D495 Ä 口径')
