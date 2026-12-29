# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db, app

IDS = [2122268, 2103216, 2108527]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in IDS:
        r = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,r.name,r.ext,r.path "
                      "from questions q join resources r on r.id=q.resource_id where q.id=?", [qid]).fetchone()
        print('=' * 100)
        print('#%d rid%d seq%s %s | %s | %s' % (r[0], r[1], r[2], r[3], r[10], r[11]))
        print('path:', r[12])
        print('题干[%d]:' % len(r[4] or ''), (r[4] or '').replace(chr(10), '\n'))
        print('选项:', r[5])
        print('答案:', (r[6] or '')[:120])
        print('解析[%d]:' % len(r[7] or ''), (r[7] or '')[:200].replace(chr(10), '\n'))
        print('images:', r[8])
        with app.app.test_request_context('/'):
            print('--- 题干渲染 ---')
            print(str(app.render_q(r[4], r[1], opt=False)))
            try:
                opts = json.loads(r[5] or '[]')
            except Exception:
                opts = []
            for i, o in enumerate(opts):
                print(' %s: %s' % ('ABCD'[i], str(app.render_q(o, r[1], opt=True))))
            jn = json.loads(r[8] or '[]')
            for fn in jn:
                print('  fig %s px=%s size=%s ink=%s kind=%s' % (fn, app._img_px(r[1], fn), app._img_size(r[1], fn), app._img_ink(r[1], fn), app._img_kind(r[1], fn)))
        print()
