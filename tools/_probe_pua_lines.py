# -*- coding: utf-8 -*-
"""量化：53644 全 132 页里，私用区字形(符号字体)与矢量线条各有多少"""
import pymupdf, sqlite3, re, collections

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
p = con.execute('SELECT path FROM resources WHERE id=53644').fetchone()[0]
doc = pymupdf.open(p)

PUA = re.compile(r'[\ue000-\uf8ff]')
feat = collections.Counter()
fonts = collections.Counter()
samples = []
for i, pg in enumerate(doc):
    txt = pg.get_text()
    n_pua = len(PUA.findall(txt))
    feat['pua_chars'] += n_pua
    if n_pua:
        for m in PUA.findall(txt)[:6]:
            samples.append((i, repr(m)))
    dr = pg.get_drawings()
    # 分数线：极扁的短横线
    lines = [d for d in dr if d['rect'].height < 1.6 and 5 < d['rect'].width < 80]
    feat['frac_lines'] += len(lines)
    slim = [d for d in dr if d['rect'].width < 3 and 5 < d['rect'].height < 26]
    feat['vert_strokes'] += len(slim)
    feat['imgs'] += len(pg.get_images(full=True))
    for b in pg.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                fonts[(s['font'], round(s['size'], 1))] += len(s['text'])
doc.close()
print('私用区字符（Symbol/Wingdings 等符号字体）总数：', feat['pua_chars'])
print('短横线（分数线候选）：', feat['frac_lines'], ' 竖/斜笔画（根号、分数线候选）：', feat['vert_strokes'])
print('页面内嵌小图总数：', feat['imgs'])
print('\n字体分布（按字符数）:')
for (f, sz), c in fonts.most_common(10):
    print('   %-28s %5.1fpt  %d 字符' % (f, sz, c))
print('\n私用区样本（页, 码位）:')
for x in samples[:12]:
    print('  ', x)
