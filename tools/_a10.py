import sqlite3,sys
sys.stderr=open('nul','w')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
for rid in (732244,737433,732242):
    path=c.execute("select path from resources where id=?",(rid,)).fetchone()[0]
    from pdfminer.high_level import extract_text
    t=extract_text(path, page_numbers=[5])
    print('===',rid,'字数',len(t),'FFFD',t.count('\ufffd'))
    print(repr(t[:400]))
