# -*- coding: utf-8 -*-
"""D264 入库后站点冒烟：预览页 + 单题页能否正常渲染新增题（含图）"""
import sys, os, json, io, glob
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import app as A

bak = sorted(glob.glob(r'E:\jin\netclass\data\backup\D264_入库_*.json'))[-1]
b = json.load(open(bak, encoding='utf-8'))
ids = [x['qid'] for x in b['new']]
rids = sorted({x['rid'] for x in b['new']})

c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

bad = []
for rid in rids:
    r = c.get('/paper/%d' % rid)
    ok = r.status_code == 200
    txt = r.get_data(as_text=True)
    print('/paper/%-6d %s len=%d' % (rid, r.status_code, len(txt)))
    if not ok:
        bad.append(('paper', rid, r.status_code))

imgq = [i for i in ids][:4]
for qid in imgq:
    r = c.get('/q/%d' % qid)
    print('/q/%-9d %s len=%d' % (qid, r.status_code, len(r.get_data(as_text=True))))
    if r.status_code != 200:
        bad.append(('q', qid, r.status_code))

# 抽题池：pickable=1 的新题应能被组卷查到
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
n_pick = con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1 AND id IN (%s)"
                     % ','.join(str(i) for i in ids)).fetchone()[0]
print('\n新增题中 pickable=1：%d / %d' % (n_pick, len(ids)))
print('异常：%s' % (bad or '无'))
