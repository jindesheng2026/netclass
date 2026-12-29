import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
for s in ('语文','英语'):
    r = db.q1("select count(*) n from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%' and subject=? and parse_status='pending'", (s,))
    r2 = db.q1("select count(*) n from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%' and subject=? and parse_status='pending' and (name like '%答案%' or name like '%解析%' or name like '%教师版%')", (s,))
    r3 = db.q1("select count(*) n from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%' and subject=? and parse_status='pending' and (name like '%期末%' or name like '%期中%' or name like '%月考%' or name like '%模拟%' or name like '%中考%' or name like '%真题%' or name like '%单元%')", (s,))
    print('%s pending %d 卷；其中带答案/解析字样 %d；整卷字样 %d' % (s, r['n'], r2['n'], r3['n']))
