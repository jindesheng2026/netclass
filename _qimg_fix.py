# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import db
import pymupdf as fitz

QID, RID = 2246981, 742343
MED = r'E:\jin\netclass\data\media\742343'
FN = 'p742343_015.png'
APPLY = '--apply' in sys.argv

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    p = c.execute('select path from resources where id=?', (RID,)).fetchone()[0]
    old = c.execute('select stem,answer,analysis,images from questions where id=?', (QID,)).fetchone()

doc = fitz.open(p)
pg = doc[2]
r = pg.rect
# 第 15 题配图：页面纵向 70.9%~81.7%，横向 4%~73%
clip = fitz.Rect(r.x0 + r.width * 0.040, r.y0 + r.height * 0.700,
                 r.x0 + r.width * 0.455, r.y0 + r.height * 0.850)
pix = pg.get_pixmap(dpi=300, clip=clip)
pix.save(os.path.join(MED, FN))
doc.close()
from PIL import Image
im = Image.open(os.path.join(MED, FN))
print('裁图 →', os.path.join(MED, FN), im.size)

NEW_STEM = (u'将纸片 △ABC 沿 DE 折叠使点 A 落在点 A′处，若∠1＝80°，∠2＝28°，则∠A 的度数为________．\n'
            u'【IMG:%s】' % FN)
NEW_ANS = u'66°'
NEW_ANL = (u'由折叠的性质：折叠是一种对称变换，它属于轴对称，折叠前后图形的形状和大小不变，位置变化，对应边和对应角相等．\n'
           u'∵点 A 落在点 A′处，∴∠AED＝∠A′ED．\n'
           u'∵∠2＝∠AEA′＝∠AED+∠A′ED＝2∠AED＝28°，∴∠AED＝14°．\n'
           u'∵C、D、A 三点共线，∴∠ADE＝180°-∠1＝180°-80°＝100°．\n'
           u'∴在 △ADE 中，∠A＝180°-∠ADE-∠AED＝180°-100°-14°＝66°．\n'
           u'故答案为：66°．')
NEW_IMGS = json.dumps([FN], ensure_ascii=False)

print('\n旧 stem  :', (old[0] or '').replace('\n', ' ⏎ '))
print('新 stem  :', NEW_STEM.replace('\n', ' ⏎ '))
print('旧 answer:', repr(old[1]))
print('新 answer:', NEW_ANS)
print('旧 images:', old[3])
print('新 images:', NEW_IMGS)

if APPLY:
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        c.execute('create table if not exists _qimg15_bak as select * from questions where 0')
        c.execute('insert into _qimg15_bak select * from questions where id=? and id not in (select id from _qimg15_bak)', (QID,))
        c.execute('update questions set stem=?, answer=?, analysis=?, images=?, has_answer=1 where id=?',
                  (NEW_STEM, NEW_ANS, NEW_ANL, NEW_IMGS, QID))
        c.commit()
        print('\n[apply] 已落库')
else:
    print('\n[dry]')
