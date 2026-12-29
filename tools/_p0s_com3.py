# -*- coding: utf-8 -*-
u"""复制到本地再开（排除 D 盘路径问题），读全文验证答案"""
import os, sys, shutil, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit

rid = int(sys.argv[1]) if len(sys.argv) > 1 else 20160
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
src = r[1]
tmp = os.path.join(ROOT, 'data', 'tmp')
os.makedirs(tmp, exist_ok=True)
local = os.path.join(tmp, 'c%d.doc' % rid)
shutil.copy2(src, local)
print(u'复制到 %s (%d 字节)' % (local, os.path.getsize(local)))

textkit.close_word()
for attempt in range(3):
    try:
        word = textkit._word_app()
        doc = word.Documents.Open(local, ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False)
        break
    except Exception as e:
        print(u'  第%d次失败 %s' % (attempt + 1, e))
        textkit.close_word()
        doc = None
if doc is None:
    sys.exit(1)
try:
    txt = doc.Content.Text
    print(u'全文 %d 字 | 答案 %s(%d) | 解析 %s(%d)' % (
        len(txt), u'答案' in txt, txt.count(u'答案'), u'解析' in txt, txt.count(u'解析')))
    print(u'段落 %d 表 %d 图形 %d 内嵌图 %d' % (
        doc.Paragraphs.Count, doc.Tables.Count, doc.Shapes.Count, doc.InlineShapes.Count))
    tbits = [t.Range.Text for t in doc.Tables]
    print(u'表格 %d 个，文本 %d 字，含答案 %d' % (
        len(tbits), sum(len(x) for x in tbits), sum(1 for x in tbits if u'答案' in x)))
    if u'答案' in txt:
        i = txt.find(u'答案')
        print(u'首个「答案」: %r' % txt[max(0, i - 60):i + 90])
    print(u'末尾 300 字: %r' % txt[-300:])
finally:
    doc.Close(False)

