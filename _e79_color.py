# -*- coding: utf-8 -*-
"""D437 step10: 彩块判据标定（站标/题型徽标 vs 照片/图形）"""
import os
import json
import numpy as np
from PIL import Image
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

cases = {2222992: '曾老师数学 logo', 2125838: '压轴题型 徽标', 1826667: '题型 徽标',
         1632988: '索道照片', 958594: '越野车照片', 1660018: '安全带照片',
         462994: '梯形图', 1736492: '四边形图', 1376985: '表格截图', 132960: '量角器'}
rows = {r['id']: r for r in json.load(open(r"E:\jin\netclass\data\export\_d437_plan2.json", encoding='utf-8'))}


def stat(rid, img):
    p = os.path.join(web.config.MEDIA_DIR, str(rid), img)
    with Image.open(p) as im:
        a = np.array(im.convert('RGB')).astype(np.int16)
    h, w, _ = a.shape
    flat = a.reshape(-1, 3)
    mx = flat.max(axis=1)
    mn = flat.min(axis=1)
    sat = (mx - mn) >= 60
    nonwhite = mx < 245
    q = (flat // 32).astype(np.int32)
    key = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
    vals, counts = np.unique(key[nonwhite], return_counts=True)
    top = counts.max() / float(flat.shape[0])
    top_col = vals[counts.argmax()]
    tc = ((top_col // 64) * 32, ((top_col // 8) % 8) * 32, (top_col % 8) * 32)
    return dict(w=w, h=h, sat=float(sat.mean()), nonwhite=float(nonwhite.mean()),
                top=float(top), top_rgb=tc)


for qid, tag in cases.items():
    r = rows.get(qid) or {'rid': None, 'img': None}
    if r['rid'] is None:
        print(tag, '(不在候选里)')
        continue
    s = stat(r['rid'], r['img'])
    print(u'%-14s %-18s %dx%d sat=%.2f top=%.2f rgb=%s' % (tag, r['img'], s['w'], s['h'], s['sat'], s['top'], s['top_rgb']))
