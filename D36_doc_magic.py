# -*- coding: utf-8 -*-
import os,glob,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH)
ids=[144464,152938,153600,1571168,1571427,1571468]
for qid in ids:
    r=c.execute('SELECT path,name FROM resources WHERE id=(SELECT resource_id FROM questions WHERE id=?)',(qid,)).fetchone()
    path,name=r
    with open(path,'rb') as f: head=f.read(8)
    magic=head.hex()
    kind='OLE2' if head[:4]==b'\xd0\xcf\x11\xe0' else ('ZIP(docx/rtf?)' if head[:2]==b'PK' else ('RTF' if head[:5]==b'{\\rtf' else 'OTHER'))
    print('qid',qid,'magic',magic,'=>',kind)
c.close()
print('\n--- 全盘关键词 PDF 检索 ---')
keys={
 20229:['健康的生活','专题08'],
 43072:['重点题型训练7','应用题（一）'],
 44672:['全真模拟卷7'],
 51843:['高频考点','数的认识'],
 51702:['高频考点','数的认识'],
 52087:['高频考点','数的认识'],
}
pdfs=glob.glob(r'D:\资料库\**\*.pdf',recursive=True)
print('库内PDF总数',len(pdfs))
for rid,ks in keys.items():
    hit=[p for p in pdfs if all(k in p for k in ks)]
    print('rid',rid,'hit',hit if hit else '无')
