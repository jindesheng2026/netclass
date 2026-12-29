import sys
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf, pdfplumber
import textkit as T

TMP = r'E:\jin\netclass\data\tmp_col3.pdf'
doc = pymupdf.open()
p = doc.new_page(width=595, height=842)
for i, s in enumerate(['1．下列说法正确的是（   ）', 'A．甲  B．乙  C．丙  D．丁', '2．求 x 的值：x+3=7',
                       '3．计算：12×5=', '4．下列图形是轴对称的是', '5．若 a>b，则下列成立的是',
                       '（1）求 a 的值', '（2）求 b 的值', '解：由题意得', '答：a=3', '（3）证明如上',
                       '（4）略']):
    p.insert_text((60, 100 + i * 30), s, fontname='china-s', fontsize=11)
for i, s in enumerate(['6．化简：(a+b)²-a²', '7．解方程：2x-5=9', '8．如图，∠A=30°，求∠B',
                       '9．计算：√16+√9', '10．已知函数 f(x)=x²', '11．证明：两直线平行',
                       '12．求三角形面积', '13．解不等式 2x>6', '14．计算 3+4×5', '15．化简分式',
                       '16．作图题', '17．探究题']):
    p.insert_text((330, 100 + i * 30), s, fontname='china-s', fontsize=11)
doc.save(TMP); doc.close()

with pdfplumber.open(TMP) as pdf:
    page = pdf.pages[0]
    g = T._gutter_x(page)
    print('gutter', g, 'bbox', page.bbox)
    left = page.crop((page.bbox[0], page.bbox[1], g, page.bbox[3]))
    right = page.crop((g, page.bbox[1], page.bbox[2], page.bbox[3]))
    for name, sub in (('left', left), ('right', right)):
        try:
            rr = sub.extract_text_lines(x_tolerance=2, y_tolerance=4)
            print(name, 'lines', len(rr))
            for r in rr:
                print('   ', r['text'])
        except Exception as e:
            print(name, 'ERR', type(e).__name__, e)
