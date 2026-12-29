import sqlite3, re, zipfile
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select id,name,ext,path from resources where is_calc=1 and coalesce(question_count,0)=0
 and parse_status='failed' and ext in ('.docx','.pdf')""").fetchall()
pat=re.compile(r'\d+\s*[+\-×xX*÷/]\s*\d+\s*=')
ok=0; zero=0; est=0
for rid,name,ext,path in rows:
    s=''
    try:
        if ext=='.docx':
            z=zipfile.ZipFile(path); s=re.sub('<[^>]+>','',z.read('word/document.xml').decode('utf8','ignore'))
        else:
            from pypdf import PdfReader
            s=''.join((p.extract_text() or '') for p in PdfReader(path).pages)
    except Exception: s=''
    n=len(pat.findall(s))
    est+=n
    if n>=10: ok+=1
    elif len(s.strip())<50: zero+=1
print('docx+pdf 共', len(rows), '有文字且含>=10个算式', ok, '无文字(疑图片版)', zero, '可切出算式总量约', est)
