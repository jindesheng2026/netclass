# -*- coding: utf-8 -*-
"""勘查：乱码/异常字符出自哪种字体、什么码位"""
import sys, re, json
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import review_kit, pdfplumber

CASES = [(31754, 'sin'), (31754, 'tan45'), (18112, 'DF')]
for rid, kw in CASES:
    pdf = review_kit.to_pdf(rid)
    if not pdf:
        print('rid', rid, '无可读 PDF'); continue
    print('==== rid', rid, pdf)
    with pdfplumber.open(pdf) as p:
        for pi, page in enumerate(p.pages, 1):
            txt = page.extract_text() or ''
            if kw not in txt:
                continue
            print('  页', pi, '命中', kw)
            fonts = {}
            for c in page.chars:
                t = c['text'] or ''
                if not t.strip():
                    continue
                fn = c.get('fontname') or ''
                fonts[fn] = fonts.get(fn, 0) + 1
            print('  字体分布:', sorted(fonts.items(), key=lambda x: -x[1])[:6])
            bad = [c for c in page.chars if (c['text'] or '') in ('\ufffd', '\u25a1')]
            print('  替换符/方框字符 %d 个' % len(bad))
            for c in bad[:15]:
                print('    U+%04X font=%s size=%.1f x0=%.1f top=%.1f' % (
                    ord(c['text']), c.get('fontname'), c['size'], c['x0'], c['top']))
            # 看该行上下文：按 top 排序取附近字符
            if bad:
                top0 = bad[0]['top']
                near = sorted([c for c in page.chars if abs(c['top'] - top0) < 15 and (c['text'] or '').strip()],
                              key=lambda c: c['x0'])
                print('  同顶行字符序列:')
                for c in near[:40]:
                    print('    x=%.1f %r font=%s size=%.1f' % (c['x0'], c['text'], c.get('fontname'), c['size']))
            break
