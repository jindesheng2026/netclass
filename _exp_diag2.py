# -*- coding: utf-8 -*-
u"""精确定位两个样本的上标 run"""
import sys, re, zipfile, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row

# ---- docx 735430：找「正比例函数」段落，逐 run 打印 vertAlign ----
p = c.execute('SELECT path FROM resources WHERE id=735430').fetchone()['path']
xml = zipfile.ZipFile(p).read('word/document.xml').decode('utf-8', 'replace')
paras = re.findall(r'<w:p\b.*?</w:p>', xml, re.S)
print(u'docx 段落数', len(paras))
for para in paras:
    txt = ''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', para, re.S))
    if u'正比例函数' in txt and u'm' in txt:
        print(u'--- 命中段落，纯文本:', txt[:120])
        runs = re.findall(r'<w:r\b.*?</w:r>', para, re.S)
        for r in runs[:36]:
            t = ''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', r, re.S))
            va = re.search(r'<w:vertAlign[^>]*w:val="([^"]+)"', r)
            sz = re.search(r'<w:sz w:val="(\d+)"', r)
            ole = (u'<w:object' in r) or (u'<m:oMath' in r) or (u'<o:OLEObject' in r)
            print(u'    %r va=%s sz=%s OLE/OMML=%s' % (t, va.group(1) if va else '-', sz.group(1) if sz else '-', ole))
        # 段落里是否有 OMML 公式
        print(u'   段落含 m:oMath:', u'<m:oMath' in para, u' 含 w:object:', u'<w:object' in para)
        break

# ---- pdf 734502：定位含 2024 的页，打印 x 2 的字符度量 ----
import pdfplumber
p2 = c.execute('SELECT path FROM resources WHERE id=734502').fetchone()['path']
with pdfplumber.open(p2) as pdf:
    for pno, page in enumerate(pdf.pages):
        chars = page.chars
        s = ''.join((ch.get('text') or '') for ch in chars)
        i = s.find(u'2024')
        if i < 0:
            continue
        # 找到 𝑥 后紧跟 2 的位置
        tgt = None
        for k in range(max(0, i - 60), i):
            if chars[k].get('text') in (u'𝑥', u'x') or chars[k].get('text') in (u'2', u'3'):
                pass
        # 直接打印 2024 前 40 个字符
        print(u'\npdf 第%d页 2024@%d，前 30 字符度量：' % (pno + 1, i))
        for ch in chars[max(0, i - 30):i + 2]:
            print(u'   %r size=%.1f top=%.1f bottom=%.1f x0=%.1f font=%s' %
                  (ch.get('text'), ch['size'], ch['top'], ch['bottom'], ch['x0'], ch['fontname'][:18]))
        break
