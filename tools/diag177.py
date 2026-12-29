# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import parser, ingest

r = sqlite3.connect(r'E:\jin\netclass\data\app.db').execute(
    "select id,name,path,ext,parse_status from resources where id=177").fetchone()
print('卷:', r)
try:
    import parser as P
    out = P.parse_resource(dict(zip(['id', 'name', 'path', 'ext', 'parse_status'], r)))
    print('parse_resource 返回: status=%r 题数=%d msg=%s' % (out[0], len(out[1]), out[2]))
except Exception as e:
    print('parse_resource 抛异常:', type(e).__name__, e)

res = ingest.parse_one(177, force=True)
print('parse_one:', res)
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('闸:', c.execute("select level,reason,note,active from pool_block where rid=177").fetchall())
c.close()
