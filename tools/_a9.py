import sqlite3,sys
sys.stderr=open('nul','w')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
path=c.execute("select path from resources where id=732244").fetchone()[0]
try:
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTChar, LTTextContainer
    print('pdfminer 可用')
    chars=[]
    for i,page in enumerate(extract_pages(path, page_numbers=[5])):
        def walk(o):
            if isinstance(o,LTChar):
                chars.append(o)
            elif hasattr(o,'__iter__'):
                for x in o: walk(x)
        walk(page)
    print('字符数',len(chars))
    # 找 cid/字形名
    for ch in chars[:0]: pass
    bad=[ch for ch in chars if ch.get_text()=='\ufffd']
    print('FFFD 字符',len(bad))
    for ch in bad[:6]:
        print('  fontname=%s glyph=%r cid=%r size=%.1f'%(ch.fontname, getattr(ch,'_text',''), getattr(ch,'cid',None), ch.size))
    # 看某个缺映射字符的底层
    if bad:
        ch=bad[0]
        print('  dir:', [a for a in dir(ch) if not a.startswith('__')][:25])
except Exception as e:
    print('pdfminer 不可用或失败:', type(e).__name__, str(e)[:120])
