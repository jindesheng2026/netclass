import sys
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf, pdfplumber
TMP = r'E:\jin\netclass\data\tmp_col2.pdf'
doc = pymupdf.open()
p = doc.new_page(width=595, height=842)
for i, s in enumerate(['1．下列说法正确的是（   ）', 'A．甲  B．乙  C．丙  D．丁', '2．求 x 的值：x+3=7']):
    p.insert_text((60, 120 + i * 40), s, fontname='china-s', fontsize=11)
for i, s in enumerate(['6．化简：(a+b)²-a²', '7．解方程：2x-5=9', '8．如图，∠A=30°，求∠B']):
    p.insert_text((330, 120 + i * 40), s, fontname='china-s', fontsize=11)
doc.save(TMP); doc.close()

with pdfplumber.open(TMP) as pdf:
    page = pdf.pages[0]
    print('bbox', page.bbox)
    ws = page.extract_words(x_tolerance=1, y_tolerance=2)
    print('words', len(ws))
    for w in ws:
        print('  %.1f..%.1f  %r' % (w['x0'], w['x1'], w['text']))
