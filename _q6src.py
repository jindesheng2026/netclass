# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
import pymupdf as fitz
IDS=[2130766,2213010,2130345,1878737,2255742,2102733]
KEY={2130766:u'先化简',2213010:u'整数解的和为',2130345:u'新的运算',1878737:u'求',2255742:u'展开式中只含有',2102733:u'279'}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        rid,path,name,ext,seq=c.execute("select q.resource_id,r.path,r.name,r.ext,q.seq from questions q join resources r on r.id=q.resource_id where q.id=?",[qid]).fetchone()
        print('='*100)
        print('#%d rid%d seq%s %s'%(qid,rid,seq,ext))
        print('path:',path)
        if ext=='.pdf':
            doc=fitz.open(path)
            hits=[]
            for pno in range(len(doc)):
                t=doc[pno].get_text()
                if KEY[qid] in t: hits.append(pno)
            print('  页数%d 命中页%s'%(len(doc),hits))
            for pno in hits[:2]:
                t=doc[pno].get_text()
                i=t.find(KEY[qid])
                print('  --- p%d ---'%(pno+1))
                print('  ',t[max(0,i-200):i+400].replace(chr(10),'~'))
            doc.close()
        else:
            import zipfile
            z=zipfile.ZipFile(path)
            xml=z.read('word/document.xml').decode('utf-8',errors='ignore')
            txt=re.sub(u'<[^>]+>',u'',xml)
            i=txt.find(KEY[qid])
            print('  docx 文本长%d 位置%d'%(len(txt),i))
            print('  ',txt[max(0,i-250):i+400] if i>=0 else txt[:400])
