# -*- coding: utf-8 -*-
import os, sys, time
src=r"D:\资料库\01 教学资源\初中\七年级\数学\单元测试\第二章达标测试卷.doc"
out=r"E:\jin\netclass\data\export\_r93_740066.pdf"
done=False
for prog in ("KWPS.Application","Word.Application"):
    try:
        import win32com.client as w
        app=w.Dispatch(prog)
        app.Visible=False
        doc=app.Documents.Open(src, ReadOnly=True)
        doc.SaveAs(out, FileFormat=17)
        doc.Close(False)
        app.Quit()
        print("converted via",prog,"exists:",os.path.exists(out))
        done=True
        break
    except Exception as e:
        print(prog,"fail:",repr(e)[:160])
        time.sleep(1)
print("DONE",done)
