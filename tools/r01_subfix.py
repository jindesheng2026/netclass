# -*- coding: utf-8 -*-
u"""R01 A 档：角标下坠——碎片行数字逐个贴回上一行的连续单大写字母
判据（全部满足才动）：
 1) 碎片行整行只有 1~4 个单数字，空格分隔
 2) 上一行以「≥2 个空格分隔的单大写字母」结尾（如 △A B C / S S）
 3) 数字个数 == 该字母序列长度
用法：无参 dry-run；--go 写库
"""
import os, sys, re, sqlite3, datetime
sys.stdout.reconfigure(encoding='utf-8')
DRY = '--go' not in sys.argv
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row

FRAG_LINE = re.compile(u'^[\\s　]*((?:[1-9][\\s　]*){1,4})$')
TAIL_LETTERS = re.compile(u'((?:[A-Z][\\s　]+){1,}[A-Z])([\\s　]*[，,；;．.、）)]*)$')
SUBS = dict(zip(u'0123456789', u'₀₁₂₃₄₅₆₇₈₉'))

def fix_text(s):
    lines = s.split(u'\n')
    out, fixed = [], 0
    for line in lines:
        m = FRAG_LINE.match(line)
        if m and out:
            prev = out[-1]
            lm = TAIL_LETTERS.search(prev)
            if lm:
                letters = re.findall(u'[A-Z]', lm.group(1))
                nums = re.findall(u'[1-9]', m.group(1))
                if len(nums) == len(letters) >= 2:
                    new = prev[:lm.start(1)]
                    for L, n in zip(letters, nums):
                        new += L + u''.join(SUBS.get(ch, ch) for ch in n)
                    new += lm.group(2)
                    out[-1] = new
                    fixed += 1
                    continue
        out.append(line)
    return u'\n'.join(out), fixed

rows = c.execute("SELECT id,resource_id,seq,pickable,stem,options FROM questions WHERE stem LIKE '%1 1 1%'").fetchall()
hit = []
for r in rows:
    new, n = fix_text(r['stem'] or u'')
    if n:
        hit.append((r, new, n))

print(u'命中可确定性修复 %d 条（总 %d，在池 %d）' % (
    len(hit), len(rows), sum(1 for r, _, _ in hit if r['pickable'])))
for r, new, n in hit[:6]:
    print(u'\n#%s rid=%s 修 %d 处' % (r['id'], r['resource_id'], n))
    print(u'  NEW: ' + new.replace(u'\n', u' ⏎ ')[:160])

if not DRY:
    BAK = '_r01_bak_20261211'
    c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    for r, new, n in hit:
        c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (r['id'],))
        c.execute('UPDATE questions SET stem=?, txt_bad=0 WHERE id=?', (new, r['id']))
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                  (r['id'], r['resource_id'], 'R01', 'subfix', u'角标下坠贴回 %d 处' % n, 2, now))
    c.commit()
    print(u'\n已写库 %d 条，备份 %s' % (len(hit), BAK))
