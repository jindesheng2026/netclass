# -*- coding: utf-8 -*-
"""R05 逐行处置（dry 默认）：只删「整行就是须知」的行，junk 与正文同行的不碰
用法 --run 写库
"""
import sqlite3, re, sys, time
DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')
JUNK = re.compile(u'答卷前[，,]考生务必|条形码粘贴|条形码横贴|粘贴条形码|粘贴好|保持条形码|'
                  u'不按以上要求作答|超出黑色矩形边框|超出答题区域书写|答案无效|密封线|装订线|'
                  u'此卷只装订|先将自己的姓名、考生号|考场号和座位号填写|试室号和座位号|'
                  u'试卷类型（A）填涂|用2B铅笔将试卷类型|非选择题必须用|卷上无效|答题无效|'
                  u'请按题号顺序在各题目的答题区域内作答')
IMG = re.compile(u'【IMG:[^】]*】')


def meat(s):
    return len(re.sub(u'\\s', '', IMG.sub('', s)))


def clean(stem):
    """返回 (新题干, 删掉的行数, 是否还有整行删不掉的须知)"""
    lines = [l for l in (stem or '').split('\n')]
    keep, dropped, stuck = [], 0, False
    for l in lines:
        if JUNK.search(l):
            rest = len(re.sub(u'\\s', '', IMG.sub('', JUNK.sub('', l))))
            if rest < 6:
                dropped += 1
                continue
            stuck = True
        keep.append(l)
    return '\n'.join(keep).strip(), dropped, stuck


c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
SQL = ("SELECT id,resource_id,stem,answer,analysis,qtype,pickable FROM questions WHERE "
       "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
       "OR stem LIKE '%装订线%' OR stem LIKE '%条形码%' OR stem LIKE '%答卷前%' OR stem LIKE '%卷上无效%'")
rows = [r for r in c.execute(SQL) if JUNK.search(r['stem'] or '')]
drop_set, upd, stuck = [], [], []
for r in rows:
    new, nd, st = clean(r['stem'])
    if nd == 0:
        stuck.append(r)
        continue
    if meat(new) < 8:
        drop_set.append((r, new, nd))
    else:
        upd.append((r, new, nd))
print('总 %d： 整题丢弃 %d / 删行保留 %d / 一行也删不掉 %d'
      % (len(rows), len(drop_set), len(upd), len(stuck)))
print('在池： 丢弃 %d / 删行 %d / 卡住 %d'
      % (sum(1 for r, *_ in drop_set if r['pickable'] == 1),
         sum(1 for r, *_ in upd if r['pickable'] == 1),
         sum(1 for r in stuck if r['pickable'] == 1)))

print('\n— 删行保留 抽 6 —')
for r, new, nd in upd[:6]:
    print('\n#%-8d rid=%-6d pick=%d 删%d行 %d→%d字' % (r['id'], r['resource_id'], r['pickable'], nd,
                                              len(r['stem']), len(new)))
    print('  新:', new[:150].replace('\n', ' ⏎ '))

print('\n— 卡住（junk 与正文同行，需人看）—')
for r in stuck:
    print('  #%-8d rid=%-6d pick=%d | %s' % (r['id'], r['resource_id'], r['pickable'],
                                            (r['stem'] or '')[:90].replace(chr(10), ' ')))

if DRY:
    print('\ndry run。')
    c.close()
    sys.exit(0)

now = time.strftime('%Y-%m-%d %H:%M:%S')
c.execute("""CREATE TABLE IF NOT EXISTS _r05_bak_%s(id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER,
  action TEXT, old_stem TEXT, old_answer TEXT, old_analysis TEXT, new_stem TEXT, backup_at TEXT)""" % TAG)
for r, new, nd in drop_set:
    c.execute('INSERT INTO _r05_bak_%s(qid,rid,action,old_stem,old_answer,old_analysis,new_stem,backup_at) '
              'VALUES(?,?,?,?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], 'drop', r['stem'], r['answer'], r['analysis'], None, now))
    c.execute("DELETE FROM questions WHERE id=?", (r['id'],))
for r, new, nd in upd:
    c.execute('INSERT INTO _r05_bak_%s(qid,rid,action,old_stem,old_answer,old_analysis,new_stem,backup_at) '
              'VALUES(?,?,?,?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], 'strip', r['stem'], r['answer'], r['analysis'], new, now))
    c.execute("UPDATE questions SET stem=? WHERE id=?", (new, r['id']))
c.commit()
print('\n已执行：丢弃 %d，删行 %d，备份 _r05_bak_%s' % (len(drop_set), len(upd), TAG))
c.close()
