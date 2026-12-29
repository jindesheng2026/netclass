# -*- coding: utf-8 -*-
u"""P0 替代方案：用全库里「同题有答案」的版本回填无答案题（题干指纹匹配）
判据：题干去空白后前 60 字完全相同 + 选项文字完全相同 + 有答案
用法：dry 只统计；--go 写库
"""
import sqlite3, sys, re, os, collections, datetime
ROOT = r'E:\jin\netclass'
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=90)
c.row_factory = sqlite3.Row
DRY = '--go' not in sys.argv

def keyof(stem, opts):
    s = re.sub(u'[\\s　]', u'', stem or u'')
    if len(s) < 12:
        return None
    o = re.sub(u'[\\s　]', u'', opts or u'')
    return (s[:60], o)

BAD = (u'见试题解答内容', u'见解析', u'答案见解析', u'略', u'解：', u'答：', u'无', u'-', u'—')


def usable(qtype, a):
    a = (a or u'').strip()
    if not a or a in BAD:
        return False
    if qtype == 'choice':
        return bool(re.fullmatch(u'[A-D]', a.upper()))
    if qtype == 'judge':
        return a in (u'对', u'错', u'正确', u'错误', u'√', u'×')
    if qtype == 'multi':
        return bool(re.fullmatch(u'[A-D]{2,4}', a.upper()))
    # fill
    return len(a) <= 12 and not re.search(u'[见（）()【】、，,；;：:]', a)


src = collections.defaultdict(list)
for r in c.execute("SELECT stem,options,answer,qtype FROM questions WHERE has_answer=1 AND qtype IN ('choice','fill','judge','multi')"):
    if not usable(r['qtype'], r['answer']):
        continue
    k = keyof(r['stem'], r['options'])
    if k:
        src[k].append(((r['answer'] or u'').strip(), r['qtype']))

tgt = c.execute("""SELECT id,resource_id,qtype,stem,options FROM questions
                   WHERE pickable=1 AND has_answer=0 AND qtype IN ('choice','fill','judge','multi')""").fetchall()
print(u'无答案客观题 %d 条' % len(tgt))
hit = miss = ambiguous = 0
got = []
for r in tgt:
    k = keyof(r['stem'], r['options'])
    if not k or k not in src:
        miss += 1; continue
    cands = src[k]
    ans = {a for a, t in cands if a}
    if len(ans) == 1:
        a = ans.pop()
        if not usable(r['qtype'], a):
            ambiguous += 1; continue
        got.append((r, a)); hit += 1
    else:
        ambiguous += 1
print(u'  可回填 %d / 指认冲突 %d / 无同题 %d' % (hit, ambiguous, miss))
for r, a in got[:8]:
    print(u'  #%s [%s] → %r  %s' % (r['id'], r['qtype'], a, (r['stem'] or u'')[:52].replace('\n', u' ')))

if DRY or not got:
    print(u'\n[dry-run]' if DRY else u'')
    sys.exit(0)

BAK = '_r17_bak_20261211'
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
for r, a in got:
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (r['id'],))
    c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (a, r['id']))
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (r['id'], r['resource_id'], 'R17', 'fill', u'同题指纹匹配回填答案 %s' % a, 2, now))
c.commit()
print(u'已回填 %d 条，备份 %s' % (len(got), BAK))
print(u'在池可抽 %d' % c.execute('SELECT count(*) FROM questions WHERE pickable=1 AND has_answer=1').fetchone()[0])
