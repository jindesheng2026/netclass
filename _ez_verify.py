# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db, app

IMG = re.compile(r'【IMG:([^】]+)】')
ids = [1696739, 1680501, 1829444, 1814306, 1706666, 2153672, 2123112]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    for qid in ids:
        r = c.execute('select stem,resource_id from questions where id=?', [qid]).fetchone()
        if not r:
            print(qid, '缺'); continue
        st, rid = r[0], r[1]
        with app.app.test_request_context('/'):
            out = app.render_q(st, rid)
        styles = re.findall(r'style="([^"]+)"', out)
        print('qid=%s rid=%s' % (qid, rid))
        for n in IMG.findall(st or ''):
            fn = n
            try:
                pw, ph = app._img_px(rid, fn)
                sz = app._img_size(rid, fn)
                fm = app._wmf_is_formula(rid, fn)
            except Exception as e:
                print('   ', fn, 'err', e); continue
            print('    %s px=%sx%s wmf=%s formula=%s' % (fn, pw, ph, sz, fm))
        print('    styles:', styles)
