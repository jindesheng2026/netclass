import sys, re
sys.path.insert(0,'E:\\jin\\netclass')
import app as A
with A.app.test_request_context('/'):
    for fn in ['p27837_074.png','p27837_075.png']:
        print(fn, 'wmf外框=',A._img_size(27837,fn), '位图=',A._img_px(27837,fn),
              '墨迹=',A._img_ink(27837,fn), 'kind=',A._img_kind(27837,fn))
    print('行高中位=',A._res_line_h(27837))
    import sqlite3
    c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
    stem=c.execute("select stem from questions where id=1295224").fetchone()[0]
    print()
    print(A.render_q(stem,27837))
