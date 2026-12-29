# -*- coding: utf-8 -*-
u"""诊断两个指数样本的源文件形态：docx 的 XML run 属性 / pdf 的字号基线"""
import sys, os, re, zipfile, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row


def docx_probe(rid, key):
    r = c.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
    z = zipfile.ZipFile(r['path'])
    xml = z.read('word/document.xml').decode('utf-8', 'replace')
    print(u'docx 大小 %.1f KB' % (len(xml) / 1024.0))
    i = xml.find(key)
    print(u'  关键词位置', i)
    seg = xml[max(0, i - 300):i + 900]
    # 压缩成可读：只保留 run 文本与关键属性
    seg = re.sub(u'<w:rPr>.*?</w:rPr>', lambda m: re.sub(u'<[^>]+>', '', m.group(0))[:0] + '[RPR]', seg, flags=re.S)
    print(u'  片段:', seg[:700].replace(u'><', u'>\n<'))


def pdf_probe(rid, key, pno_hint=None):
    import pdfplumber
    r = c.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
    with pdfplumber.open(r['path']) as pdf:
        for pno, page in enumerate(pdf.pages):
            txt = page.extract_text() or ''
            if key not in txt and key.replace(u'𝑥', u'x') not in txt:
                continue
            print(u'  命中第%d页' % (pno + 1))
            for ch in page.chars:
                pass
            # 找 key 附近字符
            chars = page.chars
            line = None
            for k in range(len(chars)):
                s = ''.join(x.get('text') or '' for x in chars[k:k + 8])
                if key[:4] in s:
                    line = k
                    break
            if line is None:
                continue
            for ch in chars[max(0, line - 3):line + 14]:
                print(u'    %r size=%.1f x0=%.1f top=%.1f bottom=%.1f font=%s' %
                      (ch.get('text'), ch['size'], ch['x0'], ch['top'], ch['bottom'], ch['fontname'][:16]))
            return
    print(u'  未命中')


print(u'=' * 60)
print(u'题1738902 / 卷735430 docx')
docx_probe(735430, u'正比例函数，则m')
print(u'\n' + u'=' * 60)
print(u'题1892822 / 卷734502 pdf')
pdf_probe(734502, u'已知')
