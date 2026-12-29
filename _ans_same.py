# -*- coding: utf-8 -*-
u"""答案误抓题干：answer 与 stem 前 40 字相同 → 清空答案（宁缺勿错）"""
import sqlite3, sys, re, csv, json, argparse, datetime
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--show', type=int, default=6)
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row

rows = c.execute("""SELECT id,resource_id,stem,answer FROM questions
    WHERE pickable=1 AND has_answer=1 AND length(answer)>=4
      AND substr(replace(stem,' ',''),1,40)=substr(replace(answer,' ',''),1,40)""").fetchall()
print(u'答案=题干前缀 %d 条 / %d 卷' % (len(rows), len(set(r['resource_id'] for r in rows))))
for r in rows[:a.show]:
    print(u'  #%d 卷%d | stem=%r | ans=%r' % (
        r['id'], r['resource_id'], (r['stem'] or u'')[:70], (r['answer'] or u'')[:50]))
p = r'data\export\答案误抓题干_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'题ID', u'卷ID', u'题干', u'答案'])
    for r in rows:
        w.writerow([r['id'], r['resource_id'], (r['stem'] or u'')[:150], (r['answer'] or u'')[:100]])
print(u'清单 -> %s' % p)
def strip_prefix(stem, ans):
    u"""去掉答案里与题干重复的前缀；剩余有明确答案标记就提取，否则返回空"""
    ns = re.sub(r'\s+', '', stem or u'')
    if len(ns) < 6:
        return ans
    na = re.sub(r'\s+', '', ans or u'')
    if not na.startswith(ns[:40]):
        return ans
    cnt = i = 0
    while i < len(ans) and cnt < len(ns):
        if not ans[i].isspace():
            cnt += 1
        i += 1
    rest = ans[i:].strip()
    m = re.search(u'(?:故答案为|答[：:]|【答案】)\\s*([^\\n。；]{1,60})', rest)
    return m.group(1).strip() if m else u''


if not a.apply:
    print(u'（dry run）')
    sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_anssame_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, payload TEXT, at TEXT)' % bak)
n = nkeep = 0
for r in rows:
    c.execute('INSERT OR REPLACE INTO %s(qid,rid,payload,at) VALUES(?,?,?,?)' % bak,
              (r['id'], r['resource_id'], json.dumps(dict(r), ensure_ascii=False), now))
    keep = strip_prefix(r['stem'], r['answer'])
    c.execute("UPDATE questions SET answer=?, has_answer=? WHERE id=?",
              (keep, 1 if keep else 0, r['id']))
    n += 1
    if keep:
        nkeep += 1
c.commit()
print(u'\n已处理 %d 条：提取出答案 %d 条，清空 %d 条' % (n, nkeep, n - nkeep))
