# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')

SRC = [
 (r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\精品解析：广东省深圳市南山区2022-2023学年七年级上学期期末数学试卷（解析版）.docx',
  r'E:\jin\netclass\data\tmp_2122268.pdf'),
 (r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\七年级（下）期末数学试卷（二）.docx',
  r'E:\jin\netclass\data\tmp_2103216.pdf'),
]
import win32com.client as win32
word = win32.gencache.EnsureDispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
for src, dst in SRC:
    print('转换', os.path.basename(src)[:40])
    try:
        if os.path.exists(dst):
            os.remove(dst)
        doc = word.Documents.Open(src, ReadOnly=True)
        doc.SaveAs2(dst, FileFormat=17)
        doc.Close(False)
        print('  ok', os.path.getsize(dst))
    except Exception as e:
        print('  失败', repr(e))
word.Quit()
