import os, win32com.client as win32
src=r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\广东省深圳市光明中学2022-2023学年七年级下学期期中数学试题（解析版）.docx"
dst=r"E:\jin\netclass\data\tmp_742217.pdf"
if not os.path.exists(src): print("源不存在"); raise SystemExit
app=win32.DispatchEx("Word.Application"); app.Visible=False
doc=app.Documents.Open(src, ReadOnly=True)
doc.SaveAs(dst, FileFormat=17)
doc.Close(False); app.Quit()
print("PDF:",os.path.exists(dst), os.path.getsize(dst) if os.path.exists(dst) else 0)
