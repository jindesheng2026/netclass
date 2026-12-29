# -*- coding: utf-8 -*-
"""D447 渲染比对：以 D447=0/1 两次渲染命中题，比较每张图的 style"""
import json
import os
import re
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

OUT = sys.argv[1]
hit = json.load(open(r"E:\jin\netclass\data\_n05_hit.json", encoding='utf-8'))
IMG_TAG = re.compile(r'<img[^>]*src="([^"]+)"[^>]*?style="([^"]*)"')


def styles(qid, rid, stem):
    with app.app.test_request_context('/q/%d' % qid):
        html = app.render_q(stem, rid)
    out = {}
    for m in IMG_TAG.finditer(html):
        src = m.group(1).rsplit('/', 1)[-1]
        out[src] = m.group(2)
    return out


def main():
    conn_sql = app.db.qall("select id,stem from questions where id in (%s)"
                           % ','.join(str(r[0]) for r in hit[:1]))
    res = {}
    # 逐题取 stem
    import sqlite3
    c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
    c.execute('PRAGMA busy_timeout=900000')
    stems = dict(c.execute("select id,stem from questions where id=? ", (0,)))
    qid_list = [r[0] for r in hit]
    for r in hit:
        row = c.execute("select stem from questions where id=?", (r[0],)).fetchone()
        res[str(r[0])] = styles(r[0], r[1], row[0] if row else '')
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print('done', len(res))


main()
