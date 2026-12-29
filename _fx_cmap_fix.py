# -*- coding: utf-8 -*-
u"""乱码修复 dry run：题干里的 � 用原卷字体 cmap（gid→unicode）还原

思路：题目 stem 里已没有 gid，所以回到原卷页，用「非 � 片段顺序匹配」
把修复后的页文本片段换回去。只在片段完整、间隔合理时替换，匹配不上就跳过。
"""
import sqlite3, sys, re, io, json, argparse, time
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf
from fontTools.ttLib import TTFont
import review_kit

ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--limit', type=int, default=30)
a = ap.parse_args()

IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row

def build_g2u(page, doc):
    g2u = {}
    for f in page.get_fonts(full=True):
        xref, basefont = f[0], f[3]
        try:
            buf = doc.extract_font(xref)[3]
            tt = TTFont(io.BytesIO(buf), fontNumber=0, lazy=False)
            cmap = tt.getBestCmap() or {}
            order = tt.getGlyphOrder()
        except Exception:
            continue
        n2u = {v: k for k, v in cmap.items()}
        m = {}
        for gid, name in enumerate(order):
            u = n2u.get(name)
            if u is not None:
                m[gid] = u
        if m:
            g2u[basefont] = m
    return g2u

def page_lines(page, doc, g2u):
    """按 y 行组拼出修复后的行文本"""
    groups = {}
    for sp in page.get_texttrace():
        fn = sp.get('font') or ''
        base = next((k for k in g2u if k.endswith(fn) or fn.endswith(k)), None)
        for (uni, gid, org, bbox) in sp.get('chars') or ():
            u = uni or 0
            ch = chr(u) if 0 < u < 0x110000 and not (0xD800 <= u <= 0xDFFF) else u'\ufffd'
            if (u == 0xFFFD or 0xD800 <= u <= 0xDFFF or 0xE000 <= u <= 0xF8FF or u == 0) and base:
                cand = g2u[base].get(gid)
                if cand:
                    ch = chr(cand)
            groups.setdefault(round(org[1] / 3.5), []).append((org[0], ch))
    out = []
    for k in sorted(groups):
        out.append((k, ''.join(c for _, c in sorted(groups[k]))))
    return out

def find_span(lines, frag):
    """把 frag（含 �）切成非 � 片段，在页面行里按顺序找，允许小间隔"""
    pieces = [p for p in re.split(u'\ufffd+', frag) if p.strip()]
    if not pieces:
        return None
    gap = 12
    for i, (k, text) in enumerate(lines):
        pos = text.find(pieces[0])
        while pos >= 0:
            start = pos
            end = pos + len(pieces[0])
            cur = text
            ok = True
            for p in pieces[1:]:
                nxt = cur.find(p, end, end + gap)
                if nxt < 0:
                    ok = False
                    break
                end = nxt + len(p)
            if ok:
                return cur[start:end]
            pos = text.find(pieces[0], pos + 1)
    return None

rows = c.execute("""SELECT q.id,q.resource_id,q.stem FROM questions q
 JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1 AND q.stem LIKE '%\ufffd%'
 AND r.subject='数学'""").fetchall()
hits = []
t0 = time.time()
for r in rows:
    if len(hits) >= a.limit:
        break
    q = {'id': r['id'], 'resource_id': r['resource_id'], 'stem': r['stem']}
    try:
        loc = review_kit.locate(q)
        pdf = loc.get('pdf')
        if not pdf or not loc.get('pages'):
            continue
        doc = pymupdf.open(pdf)
        pno = loc['pages'][0]
        page = doc[pno - 1]
        g2u = build_g2u(page, doc)
        lines = page_lines(page, doc, g2u)
        new = r['stem']
        for line in [x for x in r['stem'].split('\n') if '\ufffd' in x]:
            sp = find_span(lines, line)
            if sp and sp != line:
                new = new.replace(line, sp)
        doc.close()
        hits.append((r['id'], r['resource_id'], r['stem'], new))
    except Exception as e:
        print('[err]', r['id'], str(e)[:80])
print('扫描含�数学题 %d，尝试 %d 条，耗时 %.0fs' % (len(rows), len(hits), time.time() - t0))
for h in hits[:30]:
    print('--- q=%s rid=%s' % (h[0], h[1]))
    print('  前:', repr(re.sub('\n', '|', h[2])[:150]))
    print('  后:', repr(re.sub('\n', '|', h[3])[:150]))
    print('  变了' if h[2] != h[3] else '  未命中')
