# -*- coding: utf-8 -*-
"""调试：打印指定题每行是否命中 TRAFFIC 及命中片段。"""
import sqlite3, os, re
ROOT = r'E:\jin\netclass'; DB = os.path.join(ROOT,'data','app.db')
TRAFFIC = re.compile(
    r'微信|加微|QQ[:：]?\s*\d|联系方式|资料联系|同步课程|升学资讯|扫码|二维码|'
    r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页|密封线|装订线|条形码|'
    r'更多[^\n。]{0,10}(资料|课程|资讯)|xkb1|zxxk|菁优网|组卷网|21世纪教育网|百度文库')
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
for qid in (2104384,2225602,2144246,2176850,1865947):
    q=c.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print('====',qid)
    for fld,val in (('stem',q['stem']),('ana',q['analysis'])):
        for i,line in enumerate((val or '').split('\n')):
            m=TRAFFIC.search(line)
            if m: print(f' [{fld}#{i}] 命中<{m.group(0)}> :: {line[:100]}')
c.close()
