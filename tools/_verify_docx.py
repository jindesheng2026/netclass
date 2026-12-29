import sys, os, json, docx
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app, redeem as R, export_doc
PAPER_ORDER=[('choice','选择题'),('fill','填空题'),('calc','计算题'),('solve','解答题')]
r=R._build('八年级','上册','数学','全部',1,1,'北师大版','中')
papers=r[0] if isinstance(r,tuple) else r
p=papers[0]
out=export_doc.build(p['qs'], p['title'], False, subtitle='北师大版 · 难度 中 · 满分 100 分', order=PAPER_ORDER, compact=True)
print('docx:', out, '%.1f KB'%(os.path.getsize(out)/1024))
d=docx.Document(out)
txt='\n'.join(x.text for x in d.paragraphs)
print('段落数', len(d.paragraphs), ' 字符数', len(txt), ' 含「平移和翻折」:', '平移和翻折' in txt)
for i,para in enumerate(d.paragraphs[:30]):
    if para.text.strip().startswith('1．'):
        for j in range(i,i+4): print('  |', d.paragraphs[j].text[:120])
        break
