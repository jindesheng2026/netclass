# -*- coding: utf-8 -*-
"""摸一遍路径线索：年级/版本/城市能不能从 path 补出来。"""
import sqlite3, random

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
db = sqlite3.connect(r'E:\jin\netclass\data\app.db')
db.row_factory = sqlite3.Row


def cut(p):
    return (p or '').replace(SRC + '\\', '')


for label, where in (('年级空', "coalesce(grade,'')=''"), ('版本空', "coalesce(edition,'')=''")):
    print('=' * 8, label)
    rows = db.execute("""select path,name,grade,edition,city,category from resources
        where subject='数学' and parse_status in ('parsed','noanswer') and %s
        order by random() limit 8""" % where).fetchall()
    for r in rows:
        print(' -', cut(r['path'])[:96])
