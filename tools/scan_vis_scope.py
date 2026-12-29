# -*- coding: utf-8 -*-
r"""scan_vis_scope.py —— 视觉重解析可覆盖范围：noanswer 卷中，同目录有答案文件的"""
import sqlite3, os, re, collections

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

rows = c.execute("""select r.id, r.path, r.name, r.question_count, r.text_len, r.parse_status
                    from resources r
                    where coalesce(trim(r.stage),'') in ('小学','初中')
                      and coalesce(trim(r.dup_of),'')=''
                      and coalesce(r.internal_only,0)=0
                      and r.parse_status='noanswer'""").fetchall()
print('noanswer 卷（池内主卷）：%d' % len(rows))

# 目录内答案文件名索引
ans_re = re.compile(r'(答案|参考|解析|详解)')
bydir = {}
for r in rows:
    d = os.path.dirname(r['path'])
    if d not in bydir:
        try:
            bydir[d] = [f for f in os.listdir(d) if ans_re.search(f)]
        except Exception:
            bydir[d] = []

hit, miss = [], []
for r in rows:
    d = os.path.dirname(r['path'])
    base = os.path.splitext(os.path.basename(r['path']))[0]
    cands = [f for f in bydir.get(d, []) if f != os.path.basename(r['path'])]
    # 粗匹配：同名主干 或 同科目前缀
    subj = ''
    m = re.search(r'(数学|物理|化学|语文|英语|历史|道法|地理|生物)', r['name'] or '')
    if m:
        subj = m.group(1)
    good = [f for f in cands if (subj and subj in f) or (base[:6] and base[:6] in f)]
    (hit if good else miss).append(r)

print('  同目录能找到配套答案文件：%d 卷 / %d 题' %
      (len(hit), sum(x['question_count'] or 0 for x in hit)))
print('  找不到答案：%d 卷 / %d 题' %
      (len(miss), sum(x['question_count'] or 0 for x in miss)))

# 按学科分布
cnt = collections.Counter()
qs = collections.Counter()
for x in hit:
    m = re.search(r'(数学|物理|化学|语文|英语|历史|道法|地理|生物)', x['name'] or '')
    k = m.group(1) if m else '其他'
    cnt[k] += 1
    qs[k] += x['question_count'] or 0
print('\n可救卷按学科：')
for k, v in cnt.most_common():
    print('  %-4s %5d 卷 / %6d 题' % (k, v, qs[k]))

# text_len 分布（有文本层 = 只需补字母，扫描版 = 要整页 OCR）
print('\ntext_len 分布（可救卷）：')
buckets = [(0, 0, '无文本层（扫描版）'), (1, 500, '极短'), (501, 3000, '正常'), (3001, 10 ** 9, '长')]
for lo, hi, label in buckets:
    ss = [x for x in hit if lo <= (x['text_len'] or 0) <= hi]
    print('  %-14s %5d 卷 / %6d 题' % (label, len(ss), sum(x['question_count'] or 0 for x in ss)))

print('\n样例 12 卷：')
for x in hit[:12]:
    print('  %-7d %3d题 len=%-5d %s' % (x['id'], x['question_count'] or 0, x['text_len'] or 0, (x['name'] or '')[:46]))
c.close()
