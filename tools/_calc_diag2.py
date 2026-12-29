import sqlite3, os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select id,name,ext,path from resources where is_calc=1 and coalesce(question_count,0)=0
 and parse_status='failed' and ext in ('.docx','.pdf') order by ext limit 8""").fetchall()
import zipfile, re
for rid,name,ext,path in rows:
    s=''
    try:
        if ext=='.docx':
            z=zipfile.ZipFile(path); x=z.read('word/document.xml').decode('utf8','ignore')
            s=re.sub('<[^>]+>','',x)
        else:
            from pypdf import PdfReader
            r=PdfReader(path); s=''.join((p.extract_text() or '') for p in r.pages[:5])
            print(' pdf页数', len(r.pages), end=' ')
    except Exception as e:
        print(rid, ext, 'ERR', e); continue
    print(rid, ext, '抽取字数', len(s.strip()), '|', name[:36])
