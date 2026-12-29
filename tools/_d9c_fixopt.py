# -*- coding: utf-8 -*-
"""原卷页 -> png + 修正 #990088/#990093 选项里丢的上标"""
import os, sys, json, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import fitz
OUT = os.path.join(BASE, 'data', 'export')
pdf = fitz.open(os.path.join(OUT, 'd9c_5909.pdf'))
for i in range(len(pdf)):
    pg = pdf[i]
    pix = pg.get_pixmap(dpi=150)
    p = os.path.join(OUT, 'd9c_5909_p%d.png' % (i + 1))
    pix.save(p)
    print('page', i + 1, pix.width, pix.height, p)
pdf.close()

APPLY = os.environ.get('APPLY', '0') == '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
FIX = {
    990088: ('52x', '5\u00b2x'),
    990093: ('25', '2\u2075'),
}
bak = []
for qid, (old, new) in FIX.items():
    opts = json.loads(cur.execute("SELECT options FROM questions WHERE id=?", (qid,)).fetchone()[0])
    idx = [i for i, o in enumerate(opts) if o == old]
    print('#%d %r -> %r 命中项 %s  options=%s' % (qid, old, new, idx, opts))
    if idx and APPLY:
        bak.append({'id': qid, 'options': opts})
        for i in idx:
            opts[i] = new
        cur.execute("UPDATE questions SET options=? WHERE id=?", (json.dumps(opts, ensure_ascii=False), qid))
if APPLY:
    con.commit()
    bp = os.path.join(BASE, 'data', 'backup', 'D9C_optsup_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    json.dump(bak, open(bp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('备份', bp)
    for qid in FIX:
        print('复核', cur.execute("SELECT id, options FROM questions WHERE id=?", (qid,)).fetchone())
con.close()
