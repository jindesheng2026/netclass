# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH)
v=con.execute("SELECT resource_id, typeof(resource_id) FROM questions WHERE id=13604").fetchone()
print('rid value/type:',v)
con.close()
# 语法编译
import py_compile
py_compile.compile(os.path.join(ROOT,'app.py'),doraise=True)
print('app.py 编译通过')
