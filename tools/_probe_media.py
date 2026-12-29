# -*- coding: utf-8 -*-
import requests, time
s = requests.Session()
s.post('http://127.0.0.1:8000/login', data={'username':'web_t','password':'zhycsz59'})
for fn in ['g17648b_p1_1.png','g17648b_p1_2.png','g17648b_p1_3.png','g17648b_p1_4.png']:
    t = time.time()
    try:
        r = s.get('http://127.0.0.1:8000/media/17648/' + fn, timeout=25)
        print("%-22s %s %d 字节 %.2fs" % (fn, r.status_code, len(r.content), time.time()-t))
    except Exception as e:
        print("%-22s ERR %s" % (fn, str(e)[:60]))
t = time.time()
r = s.get('http://127.0.0.1:8000/q/1176808', timeout=40)
print("页面 %s %d 字节 %.2fs" % (r.status_code, len(r.content), time.time()-t))
import re
for m in re.finditer(r'<img[^>]+src="([^"]+)"', r.text):
    print("   img", m.group(1))
