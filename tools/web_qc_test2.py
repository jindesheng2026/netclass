# -*- coding: utf-8 -*-
r"""web_qc_test2.py <卷id> —— 通过站点解析入口触发，验证质检在 Web 路径生效"""
import requests, sqlite3, sys
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 239
s = requests.Session()
s.post('http://127.0.0.1:8000/login', data={'username': 'web_t', 'password': 'zhycsz59'}, timeout=20)
r = s.post('http://127.0.0.1:8000/paper/%d/parse' % rid, data={'force': '1'}, timeout=180, allow_redirects=True)
print('POST /paper/%d/parse -> %s | %s' % (rid, r.status_code, r.url))
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('  状态:', c.execute("select parse_status, question_count from resources where id=?", (rid,)).fetchone())
print('  pickable:', c.execute("select coalesce(sum(pickable),0) from questions where resource_id=?", (rid,)).fetchone()[0])
print('  闸:', c.execute("select level,reason,note,active from pool_block where rid=?", (rid,)).fetchall())
c.close()
