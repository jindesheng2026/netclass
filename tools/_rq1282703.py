# -*- coding: utf-8 -*-
import sys, io
sys.path.insert(0, r"E:\jin\netclass")
import app
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
stem, opts = c.execute("select stem, options from questions where id=1282703").fetchone()
print("== opt=False ==")
print(app.render_q(stem, 26606, opt=False))
print("== 选项 ==")
print(app.render_q(json.loads(opts)[0], 26606, opt=True))
