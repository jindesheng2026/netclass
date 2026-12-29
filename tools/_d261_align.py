# -*- coding: utf-8 -*-
"""验证：库内 seq 是否等于卷面题号（用原文题号行建映射）"""
import sys, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 31535
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
r = con.execute('SELECT id,name,path FROM resources WHERE id=?', (RID,)).fetchone()
print('%s %s' % (RID, r['name'][:50]))

lines, _ = textkit.extract_text_lines(r['path'], r'E:\jin\netclass\data\media\_probe261', 'p%d' % RID)
# 原文题号锚点：行首 1-3 位数字 + 顿号/全角点
anchors = []
for t in lines:
    m = re.match(r'^\s*(\d{1,3})\s*[．.、]\s*(.{0,80})', t or '')
    if m:
        anchors.append((int(m.group(1)), re.sub(r'\s+', '', m.group(2))))
print('原文题号锚点 %d 个，首尾 %s..%s' % (len(anchors), anchors[0][0] if anchors else '-', anchors[-1][0] if anchors else '-'))

qs = [dict(x) for x in con.execute(
    'SELECT seq,stem FROM questions WHERE resource_id=? ORDER BY seq', (RID,))]
pairs = []
for q in qs:
    key = re.sub(r'\s+', '', (q['stem'] or ''))[:10]
    if not key:
        continue
    for num, txt in anchors:
        if key and key in txt:
            pairs.append((q['seq'], num))
            break
print('匹配到题号 %d/%d' % (len(pairs), len(qs)))
off = [(s, n) for s, n in pairs if s != n]
print('seq≠卷面题号 的条数: %d' % len(off))
for s, n in off[:15]:
    print('   seq%-3d -> 卷面 %-3d  (差 %+d)' % (s, n, n - s))
if pairs:
    d = [(n - s) for s, n in pairs if s != n]
    print('偏差范围: %s .. %s' % (min(d) if d else 0, max(d) if d else 0))
