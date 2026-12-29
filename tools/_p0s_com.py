# -*- coding: utf-8 -*-
u"""直接用 Word/WPS COM 打开 .doc 读全文，验证「转换是否丢答案」"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.stdout.reconfigure(encoding='utf-8')
import win32com.client, pythoncom

rid = int(sys.argv[1]) if len(sys.argv) > 1 else 20160
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
path = r[2]
print(u'rid=%s %s' % (rid, path))

pythoncom.CoInitialize()
app = None
for prog in ('KWPS.Application', 'Word.Application', 'WPS.Application'):
    try:
        app = win32com.client.DispatchEx(prog)
        print(u'用 %s' % prog)
        break
    except Exception as e:
        print(u'  %s 失败 %s' % (prog, e))
if app is None:
    sys.exit(1)
app.Visible = False
app.DisplayAlerts = 0
doc = app.Documents.Open(path, ReadOnly=True)
try:
    txt = doc.Content.Text
    print(u'Content.Text 长度 %d' % len(txt))
    print(u'  含「答案」%s 次数 %d' % ('答案' in txt, txt.count(u'答案')))
    print(u'  含「解析」%s 次数 %d' % ('解析' in txt, txt.count(u'解析')))
    print(u'  段落 %d 表 %d 图形 %d 内嵌图 %d' % (
        doc.Paragraphs.Count, doc.Tables.Count, doc.Shapes.Count, doc.InlineShapes.Count))
    shapes_txt = []
    for sh in doc.Shapes:
        try:
            t = sh.TextFrame.TextRange.Text
            if t:
                shapes_txt.append(t)
        except Exception:
            pass
    print(u'  文本框节点 %d，其中含答案 %d' % (
        len(shapes_txt), sum(1 for x in shapes_txt if u'答案' in x)))
    if u'答案' in txt:
        i = txt.find(u'答案')
        print(u'  首个「答案」上下文: %r' % txt[max(0, i - 40):i + 60])
finally:
    doc.Close(False)
    try:
        app.Quit()
    except Exception:
        pass
