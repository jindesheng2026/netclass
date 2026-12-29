import sys, os, sqlite3
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
app.app.config["SERVER_NAME"] = "127.0.0.1:8000"
c = sqlite3.connect(r"data/app.db")
stem, = c.execute("select stem from questions where resource_id=727733 and seq=11").fetchone()
with app.app.test_request_context("/"):
    h = app.render_q(stem, 727733)
print(h)
