# -*- coding: utf-8 -*-
"""看未标注城市的卷到底有没有城市信息。"""
import csv, random

rows = [r for r in csv.DictReader(open(r'E:\jin\netclass\data\export\归档清单_初中批.csv', encoding='utf-8-sig'))
        if r['状态'] == '待归档' and r['城市'] == '未标注城市']
print('未标注城市 %d 卷，抽样：' % len(rows))
for r in random.sample(rows, min(15, len(rows))):
    print(' -', r['文件名'][:76])
    print('    ', r['源文件'].replace(r'E:\BaiduNetdiskDownload\初中整理266\\', '')[:90])
