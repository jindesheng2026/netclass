# -*- coding: utf-8 -*-
u"""pdf 734502：现行抽取结果 + 目标题字符度量"""
import sys, re, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import textkit, pdfplumber
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
p2 = c.execute('SELECT path FROM resources WHERE id=734502').fetchone()['path']

r = textkit.extract_pdf(p2)
txt2 = r[0] if isinstance(r, tuple) else r
lines = txt2 if isinstance(txt2, list) else str(txt2).split('\n')
lines = [x if isinstance(x, str) else str(x) for x in lines]
txt2 = '\n'.join(lines)
print(u'=== 现行抽取（含 2024 的行）===')
for ln in lines:
    if u'2024' in ln:
        print(u'  >', ln[:150])
print(u'  含 ²:', txt2.count(u'²'), u'  含 x2/𝑥2:', len(re.findall(u'[x𝑥]2', txt2)))

print(u'\n=== 目标题字符度量（找 −2024 行）===')
with pdfplumber.open(p2) as pdf:
    for pno, page in enumerate(pdf.pages):
        chars = page.chars
        s = ''.join(str(ch.get('text') or '') for ch in chars)
        idx = s.find(u'2024')
        while idx >= 0:
            # 只在含 𝑥 的行里看
            win = s[max(0, idx - 40):idx]
            if u'𝑥' in win or u'x' in win:
                print(u'第%d页 位置%d' % (pno + 1, idx))
                for ch in chars[max(0, idx - 12):idx + 4]:
                    print(u'   %r size=%.1f top=%.1f bot=%.1f x0=%.1f font=%s' %
                          (ch.get('text'), ch['size'], ch['top'], ch['bottom'], ch['x0'], ch['fontname'][:16]))
                raise SystemExit
            idx = s.find(u'2024', idx + 1)
