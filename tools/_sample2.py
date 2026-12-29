import os, sys, json
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app as A, db, redeem, export_doc
pid = None
for r in db.qall("select p.* from make_papers p where p.title like '%勾股定理%单元卷A%' order by p.id desc limit 1"):
    pid = r['id']
p = db.q1('SELECT * FROM make_papers WHERE id=?', (pid,))
qs = redeem._fetch(json.loads(p['question_ids']))
path = export_doc.build(qs, p['title'], False, subtitle='深圳 · 北师大版 · 难度 中 · 满分 100 分',
                        order=redeem.PAPER_ORDER, compact=True)
print('docx', path, os.path.getsize(path))
import win32com.client as w
pdf = r'E:\jin\netclass\data\export\_样卷2.pdf'
word = w.Dispatch('Word.Application'); word.Visible = False
doc = word.Documents.Open(path, ReadOnly=True); doc.SaveAs(pdf, FileFormat=17); doc.Close(False); word.Quit()
import pymupdf
d = pymupdf.open(pdf); print('页数', d.page_count)
for i in range(min(2, d.page_count)):
    out = r'E:\jin\netclass\data\export\_样卷2_第%d页.png' % (i+1)
    d[i].get_pixmap(dpi=110).save(out); print(out)
