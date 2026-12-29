# -*- coding: utf-8 -*-
"""全库扫 0 字节图片（页面上就是破图）。

用法：python tools/find_zero_images.py
产出：
  data/_zero_imgs.json      0 字节文件列表 ["卷ID/文件名", ...]
  data/零字节图_清单.csv    每个文件 + 被几道题引用
  data/零字节图_汇总.md     按卷汇总，列出受影响的题号
"""
import csv
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
MEDIA = 'data/media'


def main():
    zero = []
    total = 0
    for rid in os.listdir(MEDIA):
        d = os.path.join(MEDIA, rid)
        if not os.path.isdir(d):
            continue
        try:
            with os.scandir(d) as it:
                for e in it:
                    total += 1
                    try:
                        if e.is_file() and e.stat().st_size == 0:
                            zero.append('%s/%s' % (rid, e.name))
                    except OSError:
                        pass
        except OSError as ex:
            print('跳过', rid, ex)
    print('扫描 %d 个文件，0 字节 %d 个' % (total, len(zero)), flush=True)
    json.dump(zero, open('data/_zero_imgs.json', 'w', encoding='utf-8'), ensure_ascii=False)

    # 谁在引用这些空图
    ref = defaultdict(list)
    if os.path.exists('data/_refimgs.json'):
        for rid, fn in json.load(open('data/_refimgs.json', encoding='utf-8')):
            ref['%s/%s' % (rid, fn)].append(rid)
    by_res = defaultdict(list)
    orphan = 0
    for z in zero:
        by_res[z.split('/')[0]].append(z)
        if not ref.get(z):
            orphan += 1

    with open('data/零字节图_清单.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷ID', '文件', '是否被引用'])
        for z in zero:
            w.writerow([z.split('/')[0], z.split('/')[1], '是' if ref.get(z) else '否'])

    lines = ['# 零字节图片（页面上是破图）', '',
             '- 全库图片 %d 张，其中 **0 字节 %d 张**，涉及 **%d 卷**' % (total, len(zero), len(by_res)),
             '- 被题目引用的 %d 张，无人引用的 %d 张' % (len(zero) - orphan, orphan), '']
    lines.append('| 卷ID | 空图数 | 文件 |')
    lines.append('|---|---|---|')
    for rid, zs in sorted(by_res.items(), key=lambda x: -len(x[1])):
        lines.append('| %s | %d | %s |' % (rid, len(zs), ' '.join(x.split('/')[1] for x in zs[:12])
                                           + (' …' if len(zs) > 12 else '')))
    open('data/零字节图_汇总.md', 'w', encoding='utf-8').write('\n'.join(lines))
    print('涉及 %d 卷，被引用 %d 张，清单已出' % (len(by_res), len(zero) - orphan), flush=True)


if __name__ == '__main__':
    main()
