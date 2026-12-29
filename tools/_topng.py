import os, sys
src = r'E:\jin\netclass\data\export\_验收样卷.docx'
pdf = r'E:\jin\netclass\data\export\_验收样卷.pdf'
try:
    import win32com.client as w
    word = w.Dispatch('Word.Application'); word.Visible = False
    doc = word.Documents.Open(src, ReadOnly=True)
    doc.SaveAs(pdf, FileFormat=17)
    doc.Close(False); word.Quit()
    print('PDF ok', os.path.getsize(pdf))
except Exception as e:
    print('Word 不可用:', e); sys.exit(1)
import fitz
d = fitz.open(pdf)
print('页数', d.page_count)
for i in range(min(3, d.page_count)):
    p = d[i]
    pix = p.get_pixmap(dpi=110)
    out = r'E:\jin\netclass\data\export\_样卷第%d页.png' % (i+1)
    pix.save(out)
    print('出图', out, pix.width, 'x', pix.height)
