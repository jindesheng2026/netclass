# -*- coding: utf-8 -*-
"""A 档：可截断救回 —— 把「答案字段里装着整段解析」的题，截到真正的答案值。
   默认 dry（只输出清单）；--apply 才写库，写前备份原值，写后打 flag。
   判据：截断结果必须通过 parser._ans_sane（合并后的答案门）。
"""
import sys, os, re, csv, json, time, glob, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
EXP = r'E:\jin\netclass\data\export'
BAK = r'E:\jin\netclass\data\backup'
ts = time.strftime('%Y%m%d_%H%M%S')
detail_csv = os.path.join(EXP, '答案截断救回_%s%s.csv' % (ts, '' if APPLY else '_dry'))

# 只在「answer 里装着解析」的这几类原因里找候选
TARGET_REASONS = ('过程塞入', '题干回显', '解析正文开头', '选择超20字', '小问空壳', '括号不闭合')
MARK_TAGS = ('【分析】', '【详解】', '【解答】', '【点睛】', '【考点】', '【解析】', '【点评】', '【小问详解】')


def fam(why):
    return '过程塞入' if why.startswith('超长含过程') else why


def clean(v):
    v = v.strip()
    v = re.sub(r'^[：:，,、\s]+', '', v)
    v = re.sub(r'（\s*分\s*）|\([0-9]+\s*分\)', '', v)
    v = re.sub(r'\s+', ' ', v)
    # 卷面残留尾巴：复习测试 C / 系列二 / 测试 D 这类跟在答句后面的卷标
    v = re.sub(r'\s*(复习测试|阶段测试|单元测试|课时训练|随堂练习|测试)\s*[A-D]?$', '', v)
    v = re.sub(r'\s*系列[一二三四五六七八九十]$', '', v)
    v = v.strip(' 。．.，,；;')
    return v.strip()


def incomplete(v):
    """截断在半个句子上：以这些字符结尾说明答案没取全"""
    return bool(re.search(r'(是|为|：|:|，|,|、|（|\()$', v))


def seg_after(a, pos):
    """取 pos 之后的片段：到下一个标签 / 换行 / 句号为止"""
    rest = a[pos:]
    cut = len(rest)
    for tag in MARK_TAGS:
        i = rest.find(tag)
        if i >= 0:
            cut = min(cut, i)
    for ch in ('\n', '．', '。'):
        i = rest.find(ch)
        if i >= 0:
            cut = min(cut, i)
    return clean(rest[:cut])


def candidates(a, qtype):
    """按可信度返回候选：(值, 来源)"""
    out = []
    for m in re.finditer(r'【答\s*案\s*】', a):
        v = seg_after(a, m.end())
        if v:
            out.append((v, '【答案】段'))
    for m in re.finditer(r'故\s*选\s*[：:]?\s*([A-DＡ-Ｄ]{1,4})', a):
        out.append((m.group(1), '故选'))
    for m in re.finditer(r'故\s*答\s*案\s*为\s*[：:]?', a):
        v = seg_after(a, m.end())
        if v:
            out.append((v, '故答案为'))
    for m in re.finditer(r'[^【]答\s*案\s*[：:]', a):
        v = seg_after(a, m.end())
        if v:
            out.append((v, '答案：'))
    for m in re.finditer(r'答\s*[：:]', a):
        if qtype == 'fill':            # 填空题答案是「值」，不是「答：」后面的句子
            continue
        v = seg_after(a, m.end())
        if v:
            out.append((v, '答：'))
    if qtype in ('choice', 'multi'):
        letters = re.findall(r'[A-DＡ-Ｄ]', a)
        if len(set(letters)) == 1:
            out.append((letters[0], '单字母'))
    return out


def count_marks(a):
    """答案标记出现次数：多个标记通常意味着多小问，只截一个会丢前面的小问"""
    n = 0
    n += len(re.findall(r'故\s*选\s*[：:]?\s*[A-DＡ-Ｄ]{1,4}', a))
    n += len(re.findall(r'故\s*答\s*案\s*为\s*[：:]?', a))
    n += len(re.findall(r'[^【]答\s*案\s*[：:]', a))
    n += len(re.findall(r'(?<![故])答\s*[：:]', a))
    n += len(re.findall(r'【答\s*案\s*】', a))
    return n


def trim(a, stem, qtype):
    """返回 (新值, 来源)；救不回来返回 (None, 原因)"""
    if '【IMG:' in a or '【FIG:' in a:
        return None, '含图标记'
    if count_marks(a) >= 2:
        return None, '多答案标记(多小问)'
    best = None
    for v, src in candidates(a, qtype):
        v = v.replace('Ａ', 'A').replace('Ｂ', 'B').replace('Ｃ', 'C').replace('Ｄ', 'D')
        if not v:
            continue
        if incomplete(v):
            continue
        if qtype in ('choice', 'multi') and not re.match(r'^[A-D]{1,4}$', v):
            continue
        if qtype == 'judge' and not re.match(r'^(正确|错误|对|错|√|×|✓|✗)$', v):
            continue
        if len(v) > 60:
            continue
        if len(v) <= 2 and not re.search(r'[0-9A-Za-z√×]', v):
            continue                   # 「且」「于是」这种两个字不是答案
        ok, why = P._ans_sane({'stem': stem, 'qtype': qtype}, v, why=True)
        if not ok:
            continue
        if len(v) < len(a) * 0.7:          # 必须真的"截短"了，否则原值本来就干净
            best = (v, src)
            break
    if best:
        return best
    return None, '无可用答案标记'


con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
detail = sorted(glob.glob(os.path.join(EXP, '全库答案形态体检_*.csv')))[-1]
cand = []
with open(detail, encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f):
        if fam(row['拒收原因']) in TARGET_REASONS:
            cand.append((int(row['qid']), row['拒收原因']))
print('候选池 %d 条（原因：%s）' % (len(cand), '/'.join(TARGET_REASONS)))

items, miss = [], {}
for qid, why in cand:
    q = con.execute('SELECT id,resource_id,seq,qtype,stem,answer,has_answer FROM questions WHERE id=?', (qid,)).fetchone()
    if not q:
        continue
    new = trim(q['answer'] or '', q['stem'] or '', q['qtype'])
    if new[0]:
        items.append({'qid': qid, 'rid': q['resource_id'], 'seq': q['seq'], 'qtype': q['qtype'],
                      'old': q['answer'], 'new': new[0], 'src': new[1], 'reason': why})
    else:
        miss[new[1]] = miss.get(new[1], 0) + 1

print('可救回 %d 条；救不回 %d 条' % (len(items), sum(miss.values())))
for k, v in sorted(miss.items(), key=lambda t: -t[1]):
    print('  救不回·%s：%d' % (k, v))
src_c = {}
for it in items:
    src_c[it['src']] = src_c.get(it['src'], 0) + 1
print('截断来源：' + '、'.join('%s %d' % (k, v) for k, v in sorted(src_c.items(), key=lambda t: -t[1])))
by_rid = {}
for it in items:
    by_rid[it['rid']] = by_rid.get(it['rid'], 0) + 1
print('涉及 %d 卷，前 10：' % len(by_rid))
for rid, n in sorted(by_rid.items(), key=lambda t: -t[1])[:10]:
    nm = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    print('  %s %d 条  %s' % (rid, n, (nm['name'] if nm else '')[:36]))

with open(detail_csv, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', 'qtype', '原答案', '新答案', '截断来源', '原拒收原因'])
    for it in items:
        w.writerow([it['qid'], it['rid'], it['seq'], it['qtype'],
                    (it['old'] or '')[:200].replace('\n', ' '), it['new'], it['src'], fam(it['reason'])])
print('\n清单 -> %s' % detail_csv)

print('\n抽样 20 条：')
import random
random.seed(65)
for it in random.sample(items, min(20, len(items))):
    print('  %-8s %-6s %-8s %r -> %r' % (it['qid'], it['qtype'], it['src'],
                                          (it['old'] or '')[:46].replace('\n', ' '), it['new']))

if not APPLY:
    print('\n[dry] 未写库。确认后加 --apply 执行。')
    sys.exit(0)

# ---- 写库 ----
bakf = os.path.join(BAK, '答案截断救回_%s.json' % ts)
json.dump({'items': items}, open(bakf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n备份 -> %s' % bakf)

done = 0
for it in items:
    con.execute('UPDATE questions SET answer=? WHERE id=?', (it['new'], it['qid']))
    done += 1
# 台账：可截断救回
try:
    con.execute('CREATE TABLE IF NOT EXISTS quality_flags (qid INTEGER, rid INTEGER, flag TEXT, sev TEXT, '
                'detail TEXT, detected_at TEXT, source TEXT, active INTEGER, PRIMARY KEY(qid, flag))')
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    for it in items:
        con.execute('INSERT OR REPLACE INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active) '
                    'VALUES (?,?,?,?,?,?,?,?)',
                    (it['qid'], it['rid'], 'answer_trimmed', 'info',
                     '%s -> %s (%s)' % ((it['old'] or '')[:60], it['new'][:40], it['src']), now, 'D66', 1))
except Exception as e:
    print('flag 写入失败：%s' % e)
con.commit()

# 同步卷级 answer_count：只关心非空数量没变（截断不改变有/无），故不动
print('已写入 %d 条' % done)
left = con.execute("SELECT COUNT(*) c FROM questions WHERE id IN (%s)"
                   % ','.join(str(it['qid']) for it in items)).fetchone()['c']
bad = 0
for it in items:
    q = con.execute('SELECT answer FROM questions WHERE id=?', (it['qid'],)).fetchone()
    if (q['answer'] or '') != it['new']:
        bad += 1
print('回读校验：%d 条，不一致 %d 条' % (len(items), bad))
con.close()
