# -*- coding: utf-8 -*-
"""复查：高频题干 top（识别占位符类题干），并对 99 卷重算排除占位后的相邻重复率"""
import sqlite3, sys, csv, json, os
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

print('=== 全库高频题干 top 25（短题干）===')
for r in con.execute("""
    SELECT substr(stem,1,60) s, COUNT(*) c FROM questions
    WHERE length(stem) BETWEEN 1 AND 40
    GROUP BY s ORDER BY c DESC LIMIT 25
"""):
    print('  %6d  %r' % (r['c'], r['s']))
