# -*- coding: utf-8 -*-
"""同源配对回填答案里的【IMG:xxx】引用来自源卷目录，需把图片复制到目标卷目录（同名）。
用法: python _src_pair_img.py [--apply]
"""
import csv, os, re, shutil, sys

LED = r'E:\jin\netclass\data\export\同源配对回填台账_20261212.csv'
MEDIA = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]+)】')

def main():
    apply = '--apply' in sys.argv
    rows = list(csv.DictReader(open(LED, encoding='utf-8-sig')))
    need, miss_src, exist = 0, 0, 0
    seen = set()
    for r in rows:
        for name in IMG.findall(r['回填答案'] or ''):
            key = (r['目标卷'], name)
            if key in seen:
                continue
            seen.add(key)
            src = os.path.join(MEDIA, r['源卷'], name)
            dst = os.path.join(MEDIA, r['目标卷'], name)
            if not os.path.exists(src):
                miss_src += 1
                continue
            if os.path.exists(dst):
                exist += 1
                continue
            need += 1
            if apply:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
    print('IMG引用(去重) %d  需复制 %d  目标已有 %d  源缺失 %d' % (len(seen), need, exist, miss_src))
    if apply:
        print('已复制', need)

main()
