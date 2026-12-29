import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
n = db.q1("select count(*) c from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%' and parse_status='noanswer'")['c']
print('该路径 noanswer 卷:', n)
db.execute("""update resources set internal_only=1
              where path like 'E:\\BaiduNetdiskDownload\\初中整理266%' and parse_status='noanswer'""")
db.execute("""update questions set pickable=0 where resource_id in
              (select id from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%' and parse_status='noanswer')""")
print('已置 internal_only=1、题目不可挑')
