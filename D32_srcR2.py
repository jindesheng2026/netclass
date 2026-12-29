# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# rid -> 关键词
targets={
 18248:['2﹣2','30','负整数'],
 733632:['2﹣2','3⁰','负整数'],
 735270:['2x','2020','不等式'],
 735416:['kb','一次函数','k'],
 735756:['kb','一次函数'],
 735430:['y1','正比例'],
 733668:['S甲','方差','射击'],
 733698:['S甲','方差','射击'],
 18294:['中位数','m','n'],
}
for rid,kws in targets.items():
    r=db.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    if not r or not os.path.exists(r['path']):
        print('rid',rid,'MISSING'); continue
    try:
        lines,imgs=textkit.extract_docx(r['path'])
    except Exception as e:
        print('rid',rid,'ERR',e); continue
    print('='*60,'rid',rid,'lines',len(lines))
    for i,ln in enumerate(lines):
        if any(k in ln for k in kws):
            print(i,'|',ln[:120])
db.close()
