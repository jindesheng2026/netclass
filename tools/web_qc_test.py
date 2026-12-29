# -*- coding: utf-8 -*-
r"""web_qc_test.py —— 通过站点 POST /paper/177/parse 触发解析，验证质检在 Web 路径生效"""
import requests, sqlite3
s = requests.Session()
s.post('http://127.0.0.1:8000/login', data={'username': 'web_t', 'password': 'zhycsz59'}, timeout=20)
r = s.post('http://127.0.0.1:8000/paper/177/parse', data={'force': '1'}, timeout=120, allow_redirects=True)
print('POST /paper/177/parse ->', r.status_code, '| 最终 URL:', r.url)

c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('  卷177 状态:', c.execute("select parse_status, question_count from resources where id=177").fetchone())
print('  卷177 pickable 合计:', c.execute("select coalesce(sum(pickable),0) from questions where resource_id=177").fetchone()[0])
print('  卷177 闸:', c.execute("select level,reason,note from pool_block where rid=177 and coalesce(active,1)=1").fetchone())
c.close()
