# -*- coding: utf-8 -*-
"""按学科/年级算可开考率，找出商业最痛的缺口"""
import sqlite3

c = sqlite3.connect('data/app.db')
c.row_factory = sqlite3.Row

print('== 学科维度可开考率（去重卷）')
rows = c.execute("""SELECT subject, COUNT(*) n,
                           SUM(CASE WHEN answer_count>=3 THEN 1 ELSE 0 END) ok
                    FROM resources WHERE dup_of IS NULL AND question_count>0
                    GROUP BY subject ORDER BY n DESC""").fetchall()
for r in rows:
    if not r['n']:
        continue
    print('  %-6s 卷 %5d  可开考 %5d  %5.1f%%'
          % (r['subject'] or '未标', r['n'], r['ok'], 100.0 * r['ok'] / r['n']))

print('\n== 初中数理化（七/八/九年级）可开考率')
rows = c.execute("""SELECT subject, grade, COUNT(*) n,
                           SUM(CASE WHEN answer_count>=3 THEN 1 ELSE 0 END) ok
                    FROM resources WHERE dup_of IS NULL AND question_count>0
                    AND grade IN ('七年级','八年级','九年级')
                    AND subject IN ('数学','物理','化学')
                    GROUP BY subject, grade ORDER BY subject, grade""").fetchall()
tot_n = tot_ok = 0
for r in rows:
    tot_n += r['n']
    tot_ok += r['ok']
    print('  %-4s %-6s %4d 张，可开考 %4d  %5.1f%%'
          % (r['subject'], r['grade'], r['n'], r['ok'], 100.0 * r['ok'] / r['n']))
print('  合计 %d 张，可开考 %d  %.1f%%' % (tot_n, tot_ok, 100.0 * tot_ok / tot_n))

print('\n== 未解析/失败的卷：按学科（这批还没进题库）')
rows = c.execute("""SELECT subject, parse_status, COUNT(*) n FROM resources
                    WHERE dup_of IS NULL AND question_count=0
                    AND parse_status IN ('pending','failed','scanned','skipped')
                    GROUP BY subject, parse_status ORDER BY n DESC LIMIT 12""").fetchall()
for r in rows:
    print('  %-6s %-9s %4d 张' % (r['subject'] or '未标', r['parse_status'], r['n']))

print('\n== 初中数理化里整卷无答案的卷数（这批不投入就直接放弃）')
r = c.execute("""SELECT COUNT(*) n FROM resources WHERE dup_of IS NULL
                 AND answer_count=0 AND question_count>0
                 AND grade IN ('七年级','八年级','九年级')
                 AND subject IN ('数学','物理','化学')""").fetchone()
print('  %d 张' % r['n'])

c.close()
