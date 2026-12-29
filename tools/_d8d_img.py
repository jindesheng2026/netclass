import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for r in c.execute("SELECT id,images FROM questions WHERE resource_id=738903 AND images<>'' LIMIT 4"):
    print(r[0], '|', r[1])
print('--- 文件 ---')
for f in os.listdir(r'E:\jin\netclass\data\media\738903')[:4]:
    print(' ', f)
