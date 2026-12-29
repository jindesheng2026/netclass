import json,collections
d=json.load(open(r'E:\jin\netclass\data\export\_pua_stat.json'))
cnt={int(k):v for k,v in d['cnt'].items()}
sym={cp:n for cp,n in cnt.items() if 0xF020<=cp<=0xF0FF}
inv={cp:n for cp,n in cnt.items() if 0xE000<=cp<=0xEFFF}
mty={cp:n for cp,n in cnt.items() if 0xF800<=cp<=0xF8FF}
print('符号区 F020-F0FF: %d 字符 / %d 码位' % (sum(sym.values()),len(sym)))
print('不可见 E000-EFFF: %d 字符 / %d 码位' % (sum(inv.values()),len(inv)))
print('MathType F800-F8FF: %d 字符 / %d 码位' % (sum(mty.values()),len(mty)))
print('--- F0 区全部码位（按次数）')
for cp,n in sorted(sym.items(),key=lambda x:-x[1]):
    print('  U+%04X=%s %d' % (cp,chr(cp),n))
