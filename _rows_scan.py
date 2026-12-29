# -*- coding: utf-8 -*-
"""归因扫描：量化「分式碎片行」——被 extract_text_lines 切成独立行的分子/分母。
判据：行内无汉字、x 跨度 < 22% 页宽、且与上一行 y 有重叠（gap<2 / 或 top 落在上行内）。"""
import sys, random, sqlite3, io, re
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
import review_kit as RK

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
rids = [r[0] for r in conn.execute(
    "select id from resources where subject='数学' and parse_status='parsed' and question_count>0")]
random.seed(11)
samp = random.sample(rids, min(150, len(rids)))
N = len(samp)
print('数学卷总量', len(rids), '抽', N)

page_n = 0; frag_pages = 0; frag_rows_tot = 0
bad_qno_pages = 0      # 题号行紧贴碎片行的页
卷有碎片 = 0
detail = []
for rid in samp:
    try:
        pdf = RK.to_pdf(rid)
    except Exception:
        continue
    has = 0
    try:
        with pdfplumber.open(pdf) as doc:
            np = len(doc.pages)
            picks = [1] if np < 3 else [1, (np + 1) // 2]
            for pno in picks:
                page = doc.pages[pno - 1]
                W = page.width
                try:
                    lines = [r for r in page.extract_text_lines(x_tolerance=2, y_tolerance=4)
                             if (r['text'] or '').strip()]
                except Exception:
                    continue
                page_n += 1
                frags = 0
                prev = None
                for r in lines:
                    t = (r['text'] or '').strip()
                    w = (r['x1'] - r['x0'])
                    isfrag = (not HAN.search(t)) and w < 0.22 * W and len(t) <= 12
                    ovl = prev and (r['top'] < prev['bottom'] + 2) and (r['top'] >= prev['top'])
                    if isfrag and ovl:
                        frags += 1
                    if QNO.match(t) and prev is not None and r['top'] < prev['bottom'] + 2:
                        pass
                    prev = r
                # 题号行下方紧跟碎片行
                qn_bad = 0
                for i in range(1, len(lines)):
                    a, b = lines[i - 1], lines[i]
                    if QNO.match((a['text'] or '').strip()):
                        tb = (b['text'] or '').strip()
                        if (not HAN.search(tb)) and (b['x1'] - b['x0']) < 0.22 * W and b['top'] < a['bottom'] + 6:
                            qn_bad += 1
                frag_rows_tot += frags
                if frags >= 2:
                    frag_pages += 1
                if qn_bad:
                    bad_qno_pages += 1
                has = max(has, frags)
    except Exception:
        continue
    if has >= 2:
        卷有碎片 += 1
        if len(detail) < 40:
            detail.append((rid, has))

print('扫页', page_n, '含碎片行>=2的页', frag_pages, '(%.1f%%)' % (100.0 * frag_pages / max(1, page_n)))
print('碎片行合计', frag_rows_tot, '平均每页 %.1f' % (frag_rows_tot / max(1, page_n)))
print('题号行紧贴无汉字窄行的页', bad_qno_pages, '(%.1f%%)' % (100.0 * bad_qno_pages / max(1, page_n)))
print('抽样卷中至少一页有>=2碎片行', 卷有碎片, '/', N, '(%.0f%%)' % (100.0 * 卷有碎片 / N))
print('样例卷(碎片行数):', detail[:12])
