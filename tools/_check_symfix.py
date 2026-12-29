# -*- coding: utf-8 -*-
"""验证 symfont 还原效果：53644 全卷扫，看 PUA 是否变成正常符号"""
import pymupdf, sqlite3, re, collections, sys, os
sys.path.insert(0, r'E:\jin\netclass')
import symfont, map_paper

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
p = con.execute('SELECT path FROM resources WHERE id=53644').fetchone()[0]
doc = pymupdf.open(p)

left = collections.Counter()          # 还原后仍残留的 PUA 码位
hits = {'0.4x': [], '1995x': [], '6/5': [], 'x/': []}
total_fixed = 0
for pno in range(doc.page_count):
    for (y0, y1, t, x0, x1) in map_paper.page_lines(doc[pno]):
        if not t:
            continue
        for u in symfont.unmapped(t):
            left[u] += 1
        if re.search(r'[\ue000-\uf8ff]', t):
            continue
        for k in hits:
            if k in t and len(hits[k]) < 3:
                hits[k].append((pno, t[:70]))

print('=== 还原效果抽样（映射后的整行）===')
for k, v in hits.items():
    print('\n[%s]' % k)
    for pno, t in v:
        print('  p%-3d %s' % (pno, t))

print('\n=== 还原后仍认不出的 PUA 码位 ===')
for k, c in left.most_common(12):
    print('   %s  出现 %d 次' % (k, c))
print('   合计残留', sum(left.values()), '处')

# 逐字看一页：p90 的 (1/4) 那块
print('\n=== p90 逐行（前 12 行）===')
for y0, y1, t, x0, x1 in map_paper.page_lines(doc[90])[:12]:
    print('  y=%-6.1f %r' % (y0, t[:80]))
doc.close()
