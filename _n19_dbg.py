# -*- coding: utf-8 -*-
import os
import re
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

qid = 1777692
r = app.db.q1("select id,resource_id,stem from questions where id=?", (qid,))
rid = r['resource_id']
stem = r['stem']
print('rid', rid, '图数', len(re.findall(r'【IMG:([^】]+)】', stem)))
for fn in re.findall(r'【IMG:([^】]+)】', stem):
    nm = app._media_name(fn)
    print('%-20s px=%s size=%s box=%s formula=%s' % (nm, app._img_px(rid, nm), app._img_size(rid, nm),
                                                     app._wmf_size(rid, nm), app._wmf_is_formula(rid, nm)))
with app.app.test_request_context('/q/%d' % qid):
    html = app.render_q(stem, rid)
for m in re.finditer(r'<img[^>]*src="([^"]+)"[^>]*?style="([^"]*)"', html):
    print(m.group(1).rsplit('/', 1)[-1], '=>', m.group(2))

