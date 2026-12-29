# -*- coding: utf-8 -*-
u"""用 textkit 的 Word 实例（降参重试）打开 .doc 读全文，看答案在不在"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

rid = int(sys.argv[1]) if len(sys.argv) > 1 else 20160
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
path = r[2]
print(u'rid=%s %s' % (rid, path))

word = textkit._word_app()
kw = dict(ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False)
doc = word.Documents.Open(path, **kw)
try:
    txt = doc.Content.Text
    print(u'Content.Text 长度 %d  含答案 %s(%d) 含解析 %s(%d)' % (
        len(txt), u'答案' in txt, txt.count(u'答案'), u'解析' in txt, txt.count(u'解析')))
    print(u'段落 %d 表 %d 图形 %d 内嵌图 %d 图片 %d' % (
        doc.Paragraphs.Count, doc.Tables.Count, doc.Shapes.Count,
        doc.InlineShapes.Count, doc.InlineShapes.Count))
    st = []
    for sh in doc.Shapes:
        try:
            t = sh.TextFrame.TextRange.Text
            if t:
                st.append(t)
        except Exception:
            pass
    print(u'文本框 %d 个，含答案 %d' % (len(st), sum(1 for x in st if u'答案' in x)))
    if u'答案' in txt:
        i = txt.find(u'答案')
        print(u'首个「答案」: %r' % txt[max(0, i - 50):i + 80])
    tbits = []
    for t in doc.Tables:
        try:
            tbits.append(t.Range.Text)
        except Exception:
            pass
    print(u'表格文本合计 %d 字，含答案 %d 表' % (
        sum(len(x) for x in tbits), sum(1 for x in tbits if u'答案' in x)))
finally:
    doc.Close(False)
