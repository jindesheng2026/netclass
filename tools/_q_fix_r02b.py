# -*- coding: utf-8 -*-
"""R02 第三类：answer 里只有标签、没有真答案 -> 清答案、保留标签到 analysis、出池"""
import sqlite3, re, sys, time

DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')
MARK = re.compile(u'【知识点】|【考点】|【分析】|【解答】|【解析】|【详解】|【点睛】|【难度】|【专题】|【答案】|【 标注】|【标注】')
FOOT = re.compile(u'（解析版）|（学生版）|（含答案）')

c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
rows = c.execute(u"SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE has_answer=1 AND LENGTH(answer)>0 "
                 u"AND (answer LIKE '%【知识点】%' OR answer LIKE '%【考点】%' OR answer LIKE '%【 标注】%' "
                 u"OR answer LIKE '%（解析版）%' OR answer LIKE '%（学生版）%')").fetchall()

hits = []
for r in rows:
    a = r['answer'] or ''
    rest = '\n'.join(l for l in a.split('\n') if not (MARK.search(l) or FOOT.search(l)))
    if len(re.sub(u'[\\s．。；,、/：:\u3000（）()]', '', rest)) == 0:
        hits.append(r)

print('答案只剩标签、没有真答案：%d 题' % len(hits))
for r in hits[:8]:
    print('  #%-8d %-6s %s' % (r['id'], r['qtype'], (r['answer'] or '').replace('\n', ' ⏎ ')[:76]))

if DRY:
    print('\ndry run，未写库。')
    c.close(); sys.exit(0)

c.execute("""CREATE TABLE IF NOT EXISTS _r02_bak_%s(
    id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER, kind TEXT,
    old_answer TEXT, new_answer TEXT, new_pickable INTEGER, backup_at TEXT)""" % TAG)
now = time.strftime('%Y-%m-%d %H:%M:%S')
n = 0
for r in hits:
    ana = r['analysis'] or ''
    add = ('\n' + (r['answer'] or '')).strip('\n')
    if add and add not in ana:
        ana = (ana + '\n' + add).strip()
    c.execute('INSERT INTO _r02_bak_%s(qid,rid,kind,old_answer,new_answer,new_pickable,backup_at) '
              'VALUES(?,?,?,?,?,?,?)' % TAG, (r['id'], r['resource_id'], 'E', r['answer'], '', 0, now))
    c.execute('UPDATE questions SET answer=\'\', analysis=?, has_answer=0, pickable=0 WHERE id=?',
              (ana, r['id']))
    n += 1
c.commit()
print('\n已写库：%d 题清空答案、并入解析、出池' % n)
c.close()
