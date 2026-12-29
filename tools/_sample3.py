import os, sys, json
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app as A, db, redeem, export_doc
p = db.q1("select * from make_papers where title like '%勾股定理%单元卷A%' order by id desc limit 1")
qs = redeem._fetch(json.loads(p['question_ids']))
for a, tag in ((True, '答案版'),):
    path = export_doc.build(qs, p['title'], a, subtitle='深圳 · 北师大版 · 难度 中 · 满分 100 分',
                            order=redeem.PAPER_ORDER, compact=True)
    print(path)
    import win32com.client as w, pymupdf
    pdf = r'E:\jin\netclass\data\export\_答案版.pdf'
    word = w.Dispatch('Word.Application'); word.Visible = False
    doc = word.Documents.Open(path, ReadOnly=True); doc.SaveAs(pdf, FileFormat=17); doc.Close(False); word.Quit()
    d = pymupdf.open(pdf); print('页数', d.page_count)
    out = r'E:\jin\netclass\data\export\_答案版_末页.png'
    d[d.page_count-1].get_pixmap(dpi=105).save(out); print(out)

