# -*- coding: utf-8 -*-
u"""决定性实验：现行抽取能否还原上标"""
import sys, re, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import textkit

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row

# --- docx 735430 ---
p = c.execute('SELECT path FROM resources WHERE id=735430').fetchone()['path']
try:
    txt, media = textkit.extract_docx(p)
except TypeError:
    txt = textkit.extract_docx(p)
print(u'=== docx 735430 现行抽取 === 返回类型', type(txt).__name__)
lines = txt if isinstance(txt, list) else (txt or '').split('\n')
lines = [str(x) if not isinstance(x, str) else x for x in lines]
txt = '\n'.join(lines)
for ln in lines:
    if u'正比例函数' in ln or u'm2' in ln or u'm²' in ln:
        print(u'  >', ln[:110])
print(u'  含 ²:', txt.count(u'²'), u' 含 m2:', len(re.findall(u'm2', txt)))

# --- pdf 734502 ---
p2 = c.execute('SELECT path FROM resources WHERE id=734502').fetchone()['path']
print(u'\n=== pdf 734502 现行抽取 ===')
try:
    r = textkit.extract_pdf(p2)
except Exception as e:
    print(u'  ERR', e); r = None
if isinstance(r, tuple):
    txt2 = r[0]
else:
    txt2 = r or ''
for ln in txt2.split('\n'):
    if u'2024' in ln:
        print(u'  >', ln[:140])
print(u'  含 ²:', txt2.count(u'²'), u' 含 x2/𝑥2:', len(re.findall(u'[x𝑥]2', txt2)))
