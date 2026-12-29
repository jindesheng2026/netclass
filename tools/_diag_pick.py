# -*- coding: utf-8 -*-
"""诊断：pick_questions 里各段耗时"""
import os
import sqlite3
import sys
import time

sys.path.insert(0, r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=30)
c.row_factory = sqlite3.Row


def t(label, sql, args=()):
    t0 = time.time()
    rows = c.execute(sql, args).fetchall()
    print('%-46s %6.2fs  %s' % (label, time.time() - t0, rows[0][0] if rows else ''))


base = ("FROM questions q JOIN resources r ON q.resource_id=r.id "
        "WHERE r.grade='八年级' AND r.subject='数学' AND q.has_answer=1 AND r.dup_of IS NULL")
t('A 基本条件 count', 'SELECT COUNT(*) ' + base)
t('B + opts_bad/cond_bad', 'SELECT COUNT(*) ' + base + ' AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0')
t('C + random limit 60', 'SELECT q.id ' + base + ' ORDER BY random() LIMIT 60')
import app  # noqa
junk = ' AND '.join(app.JUNK_WHERE)
t('D + JUNK_WHERE count', 'SELECT COUNT(*) ' + base + ' AND ' + junk)
t('E + JUNK_WHERE random 60', 'SELECT q.id ' + base + ' AND ' + junk + ' ORDER BY random() LIMIT 60')
g, ga = app.grade_cond('八年级')
print('grade_cond:', g, ga)
