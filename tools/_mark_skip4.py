import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
ids = [727738, 738674, 738675, 738734, 738736]
for i in ids:
    db.execute("update resources set parse_status='skipped', parse_msg='题号/答案结构缺失，按严格口径放弃', internal_only=1 where id=?", (i,))
print('已标 skipped:', ids)
