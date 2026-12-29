import os, sys, sqlite3
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
for qid in (850215, 2206104, 1937966, 1948047):
    q = conn.execute('select id,resource_id,seq,stem,options,images from questions where id=?', (qid,)).fetchone()
    if not q:
        print(qid, 'NOT FOUND'); continue
    d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4], images=q[5])
    print('=' * 70)
    print('#%d 卷%d seq%s images=%s' % (qid, q[1], q[2], q[5]))
    print('stem:', (q[3] or '')[:120].replace('\n', ' | '))
    try:
        box = RK.locate_box(d)
        print('locate:', box)
    except Exception as e:
        print('locate ERR', type(e).__name__, e)
    try:
        fn = RK.render_crop(int(q[1]), d)
        print('render_crop ->', fn, 'exists', bool(fn and os.path.exists(os.path.join(RK.CACHE, fn))))
    except Exception as e:
        print('render ERR', type(e).__name__, e)
    try:
        pdf = RK.to_pdf(int(q[1]))
        print('pdf:', pdf, os.path.exists(pdf))
    except Exception as e:
        print('to_pdf ERR', type(e).__name__, e)
