# -*- coding: utf-8 -*-
"""直接用 app.render_q 复验解析字段的渲染结果（避开角色权限），并抽查 /media 是否 200"""
import os, sys, re, sqlite3, requests
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A

conn = sqlite3.connect(r"data/app.db")
B = 'http://127.0.0.1:8000'
QIDS = (1692099, 85207, 79712, 152993, 175049, 246827)
with A.app.test_request_context('/'):
    for qid in QIDS:
        rid, ana = conn.execute("SELECT resource_id, analysis FROM questions WHERE id=?", (qid,)).fetchone()
        ana = ana or ''
        out = A.render_q(ana, rid)
        raw = len(re.findall(r'【IMG', out))
        imgs = re.findall(r'src="(/media/[^"]+)"', out)
        st = []
        for s in imgs[:4]:
            rr = requests.get(B + s, timeout=10)
            st.append(rr.status_code)
        print('题 %d 渲染后裸标记 %d 图 %d 张 状态 %s' % (qid, raw, len(imgs), st))
