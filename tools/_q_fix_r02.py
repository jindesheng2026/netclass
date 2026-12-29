# -*- coding: utf-8 -*-
"""R02 答案混解析 —— 全库同类扫描 + 分流处置（dry 默认，--run 写库）

判据扩到全库（原来只看 fill/choice/judge 且 len>18，漏掉 solve 卷和短答案）：

  A 尾部标签残留（【知识点】/【考点】/（解析版）/（学生版）…） -> 截行，答案本体保留
  B 有明确结论（答：/故答案为）                                 -> 属题型判错（R03），只统计
  C 纯推理无结论（解：… 没有可判分结论）                        -> 出池 pickable=0
  D 选项串进答案（A B C D 塞进 answer）                         -> 出池，等重解析
  E 其他（多小问带「解：」，啰嗦但能用）                        -> 不动

用法：
  python tools\\_q_fix_r02.py            # dry run
  python tools\\_q_fix_r02.py --run      # 写库，备份表 _r02_bak_日期
"""
import sqlite3, re, sys, time

DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')

MARK = re.compile(u'【知识点】|【考点】|【分析】|【解答】|【解析】|【详解】|【点睛】|【难度】|【专题】|【答案】')
FOOT = re.compile(u'（解析版）|（学生版）|（含答案）')
CONCL = re.compile(u'答：|故答案为|故填|答案为')
SOLVE_HEAD = re.compile(u'^\\s*解：|^\\s*分析：|^\\s*解析：|根据题意|由题意')
OPTISH = re.compile(u'\\b[A-D][．.、]')
LONG = re.compile(u'故答案为|解：|答：|解析|根据|本题')

c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row

SQL = (u"SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE has_answer=1 AND ("
       u"answer LIKE '%【知识点】%' OR answer LIKE '%【考点】%' OR answer LIKE '%【详解】%' "
       u"OR answer LIKE '%【分析与解答】%' OR answer LIKE '%（解析版）%' OR answer LIKE '%（学生版）%' "
       u"OR (qtype IN ('fill','choice','judge') AND LENGTH(answer)>18))")
rows = c.execute(SQL).fetchall()
hit = [r for r in rows if LONG.search(r['answer'] or '') or MARK.search(r['answer'] or '')
       or FOOT.search(r['answer'] or '')]
print('粗筛 %d 行，真正带标签/长答案 %d 题' % (len(rows), len(hit)))


def split(r, is_r02):
    a = (r['answer'] or '').strip()
    if is_r02 and OPTISH.search(a) and r['qtype'] != 'choice':
        return 'D', None
    m = MARK.search(a) or FOOT.search(a)
    if m:
        i = a.rfind('\n', 0, m.start())
        head = a[:i if i > 0 else 0].strip(' \n．。；,')
        tail = a[i if i > 0 else 0:]
        tail_lines = [l for l in tail.split('\n') if l.strip()]
        # 尾巴里每一行都得是标签行，才允许整行截掉（防止把答案主体切走）
        only_marks = bool(tail_lines) and all(MARK.search(l) or FOOT.search(l) for l in tail_lines)
        good = len(re.sub(u'[\\s．。；,、/]', '', head)) >= 1
        if good and only_marks and not MARK.search(head) and not FOOT.search(head):
            return 'A', head
        return 'E', None
    if not is_r02:
        return 'E', None
    if CONCL.search(a):
        return 'B', None
    if SOLVE_HEAD.search(a):
        return 'C', None
    return 'E', None


plan = {'A': [], 'B': [], 'C': [], 'D': [], 'E': []}
for r in hit:
    is_r02 = r['qtype'] in ('fill', 'choice', 'judge') and len(r['answer'] or '') > 18
    k, new = split(r, is_r02)
    plan[k].append((r, new))

print('分流：A可截尾 %d｜B该改题型 %d｜C该出池 %d｜D选项串入 %d｜E不动 %d'
      % (len(plan['A']), len(plan['B']), len(plan['C']), len(plan['D']), len(plan['E'])))

print('\n--- A 类抽样（前 8，看长度变化）---')
for r, new in plan['A'][:8]:
    old = (r['answer'] or '').replace('\n', ' ⏎ ')
    print('#%-8d %-6s %d→%d\n  尾: …%s\n  新尾: …%s\n  新全: %s'
          % (r['id'], r['qtype'], len(r['answer'] or ''), len(new),
             old[-40:], new[-40:], new[:50]))

if DRY:
    print('\ndry run，未写库。')
    c.close()
    sys.exit(0)

c.execute("""CREATE TABLE IF NOT EXISTS _r02_bak_%s(
    id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER, kind TEXT,
    old_answer TEXT, new_answer TEXT, new_pickable INTEGER, backup_at TEXT)""" % TAG)
now = time.strftime('%Y-%m-%d %H:%M:%S')
n_a = n_cd = 0
for r, new in plan['A']:
    c.execute('INSERT OR REPLACE INTO _r02_bak_%s(qid,rid,kind,old_answer,new_answer,new_pickable,backup_at) '
              'VALUES(?,?,?,?,?,?,?)' % TAG, (r['id'], r['resource_id'], 'A2', r['answer'], new, 1, now))
    c.execute('UPDATE questions SET answer=? WHERE id=?', (new, r['id']))
    n_a += 1
for k in ('C', 'D'):
    for r, _ in plan[k]:
        c.execute('INSERT OR REPLACE INTO _r02_bak_%s(qid,rid,kind,old_answer,new_answer,new_pickable,backup_at) '
                  'VALUES(?,?,?,?,?,?,?)' % TAG, (r['id'], r['resource_id'], k, r['answer'], r['answer'], 0, now))
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
        n_cd += 1
c.commit()
print('\n已写库：A 截尾 %d 题，C+D 出池 %d 题；备份 _r02_bak_%s' % (n_a, n_cd, TAG))
c.close()
