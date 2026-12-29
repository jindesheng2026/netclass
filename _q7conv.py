# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')

SRC = {
    'docx': (r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教版（上海试用本）\【上海54】八上数学一课一练\17.1 一元二次方程的概念 同步练习.docx',
             r'E:\jin\netclass\data\tmp_1784843.pdf'),
    'doc': (r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\【人教版】七上：1.1《正数和负数》课时练习（含答案）_2.doc',
            r'E:\jin\netclass\data\tmp_2152498.pdf'),
}

import win32com.client as win32
word = win32.gencache.EnsureDispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
for kind, (src, dst) in SRC.items():
    print('转换', kind, os.path.basename(src))
    try:
        if os.path.exists(dst):
            os.remove(dst)
        doc = word.Documents.Open(src, ReadOnly=True)
        doc.SaveAs2(dst, FileFormat=17)
        doc.Close(False)
        print('  →', dst, os.path.exists(dst), os.path.getsize(dst) if os.path.exists(dst) else 0)
    except Exception as e:
        print('  失败', repr(e))
        print('  文件是否已生成:', os.path.exists(dst))
word.Quit()
print('done')
