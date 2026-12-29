import glob, os, sqlite3
main = sqlite3.connect(r'E:\jin\netclass\data\app.db')
mt = set(r[0] for r in main.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"))
files = sorted(glob.glob(r'D:\备份\netclass\app-*.db'))
print('主库表:', len(mt))
for f in files[-2:]:
    c = sqlite3.connect(f)
    bt = set(r[0] for r in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"))
    print(os.path.basename(f), len(bt), 'missing:', mt - bt, 'extra:', bt - mt)
    c.close()
print('backup.py 表清单：')
import io
src = io.open(r'E:\jin\netclass\backup.py', encoding='utf-8').read()
print(src[:1600])
