import sys, os, json, glob, time
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app, redeem as R, export_doc, fitz
PAPER_ORDER=[('choice','选择题'),('fill','填空题'),('calc','计算题'),('solve','解答题')]
r=R._build('八年级','上册','数学','全部',1,1,'北师大版','中')
p=(r[0] if isinstance(r,tuple) else r)[0]
docx=export_doc.build(p['qs'], '第1章 勾股定理 · 单元卷A（修复验证）', False,
                      subtitle='北师大版 · 难度 中 · 满分 100 分', order=PAPER_ORDER, compact=True)
src=r'E:\jin\netclass\data\export\_验证_修复后样卷.docx'
if os.path.exists(src): os.remove(src)
os.replace(docx, src)
pdf=src.replace('.docx','.pdf')
import win32com.client as w
word=w.Dispatch('Word.Application'); word.Visible=False
d=word.Documents.Open(src, ReadOnly=True); d.SaveAs(pdf, FileFormat=17); d.Close(False); word.Quit()
f=fitz.open(pdf); print('页数', f.page_count)
out=r'E:\jin\netclass\data\export\_验证_修复后第1页.png'
f[0].get_pixmap(dpi=115).save(out)
print('出图', out, os.path.getsize(out)//1024, 'KB')
