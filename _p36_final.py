import sqlite3, json, urllib.request
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = c.cursor()
print("pool:", cur.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
print("opts_bad:", cur.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0])
r = cur.execute("SELECT options,answer FROM questions WHERE id=2184979").fetchone()
print("2184979 ans", r[1], json.loads(r[0]))
# 服务端口
import socket
s = socket.socket(); s.settimeout(3)
print("port8000:", s.connect_ex(("127.0.0.1",8000))==0)
