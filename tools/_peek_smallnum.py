# -*- coding: utf-8 -*-
import csv, glob, re, os, sys
sys.stdout.reconfigure(encoding='utf-8')
f = sorted(glob.glob(r'E:\jin\netclass\data\export\全库答案形态体检_*.csv'))[-1]
print(os.path.basename(f))
n = 0
with open(f, encoding='utf-8-sig', newline='') as fh:
    for row in csv.DictReader(fh):
        if row['拒收原因'] != '以题号开头':
            continue
        if re.match(r'^\d{1,3}\s*[．.、]\s*[0-9]', row['答案']):
            n += 1
            if n <= 12:
                print('  %-9s %-4s %-5s %r' % (row['qid'], row['学科'], row['qtype'], row['答案'][:60]))
print('合计 %d' % n)
