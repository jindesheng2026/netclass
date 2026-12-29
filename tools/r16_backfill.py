# -*- coding: utf-8 -*-
u"""R16：从自身解析的「最后一处结论」回补答案（只补确定档）
判据：解析里「故答案为/正确答案/答案为/故选」的【最后一处】
     + 结论之后剩余正文（去图标记/点评）≤80 字
     + choice 必须 A-D 单字母；judge 必须对错；fill ≤12 字不含标点
用法：--go 写库
"""
import sqlite3, re, sys, datetime, os, collections
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row
DRY = '--go' not in sys.argv

PAT = re.compile(u'(?:故答案为|正确答案(?:是|为)?|答案为|故选)\\s*[：:]?\\s*([^\\s，,。；;：:]{1,20})')
IMG = re.compile(u'【IMG:[^】]+】')
rows = c.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions "
                 "WHERE pickable=1 AND has_answer=0 AND analysis IS NOT NULL AND LENGTH(analysis)>6").fetchall()
got = []
stat = collections.Counter()
for r in rows:
    ana = r['analysis'] or u''
    ms = list(PAT.finditer(ana))
    if not ms:
        continue
    m = ms[-1]
    v = (m.group(1) or u'').strip().strip(u'．。.')
    tail = IMG.sub(u'', ana[m.end():])
    tail = re.sub(u'【点评】?', u'', tail)
    tail = re.sub(u'[\\s，,。．.；;：:]', u'', tail)
    if len(tail) > 80 or not v:
        continue
    t = r['qtype']
    if t == 'choice' and re.fullmatch(u'[A-D]', v):
        pass
    elif t == 'judge' and v in (u'对', u'错', u'正确', u'错误', u'√', u'×'):
        pass
    elif t == 'fill' and len(v) <= 12 and not re.search(u'[（）()【】、，,；;：:]', v):
        pass
    else:
        continue
    stat[t] += 1
    got.append((r, v))

for k, v in stat.most_common():
    print(u'%s 回补 %d' % (k, v))
print(u'合计 %d' % len(got))
if DRY:
    for r, v in got[:8]:
        print(u'  #%s %s → %r' % (r['id'], r['qtype'], v))
    print(u'\n[dry-run]')
    sys.exit(0)

BAK = '_r16_bak_20261211'
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
for r, v in got:
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (r['id'],))
    c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (v, r['id']))
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (r['id'], r['resource_id'], 'R16', 'fill', u'从解析末尾结论回补答案 %s' % v, 2, now))
c.commit()
print(u'\n已回补 %d 条，备份 %s' % (len(got), BAK))
print(u'在池可抽（has_answer=1）%d' % c.execute('SELECT count(*) FROM questions WHERE pickable=1 AND has_answer=1').fetchone()[0])
