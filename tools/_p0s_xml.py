# -*- coding: utf-8 -*-
u"""查 .doc 转 docx 后，正文 XML 里有没有「答案」、是否藏在文本框/内容控件"""
import os, sys, sqlite3, zipfile, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

rid = int(sys.argv[1]) if len(sys.argv) > 1 else 20160
c = sqlite3.connect(r'data/app.db', timeout=60); c.row_factory = sqlite3.Row
r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
cache = os.path.join(ROOT, 'data', 'cache_doc')
os.makedirs(cache, exist_ok=True)
p = r['path']
print(u'源文件', p, os.path.exists(p))
if p.lower().endswith('.doc'):
    docx = textkit.convert_doc(p, cache)
else:
    docx = p
print(u'docx', docx)
z = zipfile.ZipFile(docx)
xml = z.read('word/document.xml').decode('utf-8', 'ignore')
print(u'  文档XML长度 %d' % len(xml))
print(u'  含「答案」 %s 次数 %d' % ('答案' in xml, xml.count(u'答案')))
print(u'  含「解析」 %s 次数 %d' % ('解析' in xml, xml.count(u'解析')))
print(u'  txbxContent 块 %d' % xml.count('txbxContent'))
print(u'  w:sdt 块 %d' % xml.count('<w:sdt>'))
print(u'  w:tbl 表 %d' % xml.count('<w:tbl>'))
lines, _ = textkit.extract_text_lines(p, os.path.join(ROOT, 'data', 'media', str(rid)), 'p%d' % rid)
print(u'  extract 行数 %d，其中含「答案」%d 行' % (len(lines), sum(1 for x in lines if u'答案' in x)))
# 从 XML 里剥出纯文本粗略统计
plain = re.sub(u'<[^>]+>', u' ', xml)
print(u'  XML 纯文本里「答案」出现 %d 次' % plain.count(u'答案'))
