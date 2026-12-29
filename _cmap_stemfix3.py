# -*- coding: utf-8 -*-
u"""乱码题干整题替换：新题块骨架 >= 阈值且新题干不含 FFFD 时才换，保留旧图标记
用法: python _cmap_stemfix3.py --dry 27066    (--apply 写库)
"""
import sqlite3, sys, re, difflib, time
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser, parse_v2

FFFD = u'\ufffd'
SKIP = re.compile(u'[\\s，。、；：？！（）()【】\\[\\]．.…·“”"\'|]+')
IMGRE = re.compile(u'【(?:IMG|FIG)[^】]*】')
DRY = '--dry' in sys.argv
THR = 0.80
vols = [int(x) for x in sys.argv[1:] if x.isdigit()]


def skel(s):
    return SKIP.sub('', (s or '').replace(FFFD, ''))


c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _cmap_stem_bak(qid INT PRIMARY KEY, rid INT, old_stem TEXT, new_stem TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
st = {'vol': 0, 'hit': 0, 'skip': 0, 'short': 0, 'fffd_new': 0}

for rid in vols:
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    lines, _ = textkit.extract_text_lines(r['path'], media_dir=None, prefix='r')
    lines = parse_v2.prep_lines(lines)
    newqs = parser.parse_lines(lines, unit_hint='', subject='数学')
    oldqs = c.execute("SELECT id,seq,stem FROM questions WHERE resource_id=? AND pickable=1 AND stem LIKE ?",
                      (rid, u'%' + FFFD + u'%')).fetchall()
    print('=' * 72)
    print(u'卷 %s %s 乱码题 %d 新题块 %d' % (rid, (r['name'] or '')[:38], len(oldqs), len(newqs)))
    st['vol'] += 1
    for q in oldqs:
        old = q['stem'] or ''
        osk = skel(old)
        best, br = None, 0.0
        for nq in newqs:
            ns = nq.get('stem') or ''
            nsk = skel(ns)
            if not nsk or FFFD in ns:
                continue
            if abs(len(nsk) - len(osk)) > max(8, len(osk) * 0.35):
                continue
            r0 = difflib.SequenceMatcher(None, osk, nsk).ratio()
            if r0 > br:
                best, br = ns, r0
        if not best or br < THR:
            st['skip'] += 1
            print(u'  题%s 跳过（相似 %.2f）' % (q['id'], br))
            continue
        if len(skel(best)) < len(osk) * 0.9:
            st['short'] += 1
            print(u'  题%s 跳过（新题干短 %.2f）' % (q['id'], br))
            continue
        # 保留旧题干里的图标记（新题干没有的）
        new = best
        miss = [m for m in IMGRE.findall(old) if m not in new]
        if miss:
            new = new.rstrip() + u' ' + u' '.join(miss)
        st['hit'] += 1
        print(u'  题%s 采用 相似%.2f' % (q['id'], br))
        print(u'    旧: %r' % old[:104])
        print(u'    新: %r' % new[:104])
        if not DRY:
            c.execute('INSERT OR REPLACE INTO _cmap_stem_bak VALUES(?,?,?,?,?)', (q['id'], rid, old, new, now))
            c.execute('UPDATE questions SET stem=? WHERE id=?', (new, q['id']))
    if not DRY:
        c.commit()
print()
print(u'卷%d 采用%d 跳过%d 短%d' % (st['vol'], st['hit'], st['skip'], st['short']))
