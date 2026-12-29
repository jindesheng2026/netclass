# -*- coding: utf-8 -*-
"""R05 分级处置（dry 默认）
   pure  : 去掉须知行后几乎不剩内容 → 整题丢弃（答题卡页脚/装订提示被切成题）
   tail  : 须知全在尾部、前面有实质正文 → 截尾
   hold  : 须知在前/中间且后面还有正文（双栏串行）→ 不动，出名单
用法： --run 写库
"""
import sqlite3, re, sys, time
DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')
JUNK = re.compile(u'答卷前[，,]考生务必|条形码粘贴|条形码横贴|粘贴条形码|粘贴好|保持条形码|'
                  u'不按以上要求作答|超出黑色矩形边框|超出答题区域书写|答案无效|密封线|装订线|'
                  u'此卷只装订|先将自己的姓名、考生号|考场号和座位号填写|试室号和座位号|'
                  u'试卷类型（A）填涂|用2B铅笔将试卷类型|非选择题必须用')
IMG = re.compile(u'【IMG:[^】]*】')


def meat(s):
    s = IMG.sub('', s)
    s = re.sub(u'\\s', '', s)
    return len(s)


def classify(stem):
    lines = [l.strip() for l in (stem or '').split('\n') if l.strip()]
    if not lines:
        return 'pure', ''
    marks = [i for i, l in enumerate(lines) if JUNK.search(l)]
    if not marks:
        return 'no_junk', ''
    body = [l for l in lines if not JUNK.search(l)]
    left = '\n'.join(body)
    if meat(left) < 8:
        return 'pure', left
    if marks[-1] == len(lines) - 1:
        return 'tail', left
    return 'hold', left


c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
SQL = ("SELECT id,resource_id,stem,answer,analysis,qtype,pickable,has_answer FROM questions WHERE "
       "stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' OR stem LIKE '%密封线%' "
       "OR stem LIKE '%装订线%' OR stem LIKE '%条形码%' OR stem LIKE '%答卷前%'")
rows = [r for r in c.execute(SQL) if JUNK.search(r['stem'] or '')]
grp = {'pure': [], 'tail': [], 'hold': [], 'no_junk': []}
for r in rows:
    k, left = classify(r['stem'])
    grp[k].append((r, left))
print('总 %d 题： pure %d / tail %d / hold %d / no_junk %d'
      % (len(rows), len(grp['pure']), len(grp['tail']), len(grp['hold']), len(grp['no_junk'])))
print('在池： pure %d / tail %d / hold %d'
      % tuple(sum(1 for r, _ in grp[k] if r['pickable'] == 1) for k in ('pure', 'tail', 'hold')))

print('\n— pure 抽 5 —')
for r, left in grp['pure'][:5]:
    print('  #%-8d len=%d pick=%d 剩余:[%s]' % (r['id'], len(r['stem'] or ''), r['pickable'], left[:40]))
print('\n— tail 抽 5 —')
for r, left in grp['tail'][:5]:
    print('  #%-8d %d→%d pick=%d 尾:%s' % (r['id'], len(r['stem'] or ''), len(left), r['pickable'],
                                            left[-40:].replace(chr(10), ' ⏎ ')))
print('\n— hold 全部 —')
for r, left in grp['hold']:
    print('  #%-8d rid=%-6d pick=%d len=%d | %s' % (r['id'], r['resource_id'], r['pickable'],
                                                    len(r['stem'] or ''), left[:70].replace(chr(10), ' ')))

if DRY:
    print('\ndry run。')
    c.close()
    sys.exit(0)

now = time.strftime('%Y-%m-%d %H:%M:%S')
c.execute("""CREATE TABLE IF NOT EXISTS _r05_bak_%s(id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER,
    action TEXT, old_stem TEXT, old_answer TEXT, old_analysis TEXT, new_stem TEXT, backup_at TEXT)""" % TAG)
for r, left in grp['pure']:
    c.execute('INSERT INTO _r05_bak_%s(qid,rid,action,old_stem,old_answer,old_analysis,new_stem,backup_at) '
              'VALUES(?,?,?,?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], 'drop', r['stem'], r['answer'], r['analysis'], None, now))
    c.execute("DELETE FROM questions WHERE id=?", (r['id'],))
for r, left in grp['tail']:
    c.execute('INSERT INTO _r05_bak_%s(qid,rid,action,old_stem,old_answer,old_analysis,new_stem,backup_at) '
              'VALUES(?,?,?,?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], 'tail', r['stem'], r['answer'], r['analysis'], left, now))
    c.execute("UPDATE questions SET stem=? WHERE id=?", (left.strip(), r['id']))
c.commit()
print('\n已执行：丢弃 %d 题，截尾 %d 题；备份 _r05_bak_%s' % (len(grp['pure']), len(grp['tail']), TAG))
c.close()
