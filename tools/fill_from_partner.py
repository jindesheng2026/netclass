# -*- coding: utf-8 -*-
"""用同目录答案版回填整卷无答案的卷（题干指纹配对，不用题号）

配对口径：
  1) 去符号题干完全相等 → 直接采用（要求 ≥12 字）
  2) 否则相似度 ≥0.78，且唯一最优（次优 ≤最优-0.12）
题型必须一致；答案先清洗，洗不干净就不填。

用法：
  python tools/fill_from_partner.py dry      # 只算不写
  python tools/fill_from_partner.py run      # 写库（自动备份）
"""
import csv
import difflib
import os
import re
import sqlite3
import sys

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)

LIST = 'data/export/可配对答案版_清单.csv'
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()
SIM = 0.78
MINLEN = 12

PUNCT = re.compile(r'[\s　（）()【】\[\]“”"\',，。．.、；;：:？?！!·—_\-]')
ANS_LEAD = re.compile(r'^\s*(【答案】|答案\s*[：:]|故选\s*|故答案为\s*|答\s*[：:])\s*')
TAIL = re.compile(r'(【分析】|【详解】|【解析】|【点睛】|【解答】).*$', re.S)


def norm(s):
    return PUNCT.sub('', s or '')


def clean_answer(qtype, ans):
    s = (ans or '').strip()
    if not s:
        return ''
    s = ANS_LEAD.sub('', s)
    s = TAIL.sub('', s).strip()
    s = s.split('\n')[0].strip()
    if qtype in ('choice', 'multi'):
        if not re.fullmatch(r'[\sA-Ha-h,，、;；.．]*', s):
            return ''
        letters = sorted(set(re.findall(r'[A-H]', s.upper())))
        if not letters:
            return ''
        if qtype == 'choice' and len(letters) > 1:
            return ''
        return ''.join(letters)
    if qtype == 'judge':
        head = s[:6]
        if re.search(r'正确|√|^对', head):
            return '正确'
        if re.search(r'错误|×|^错', head):
            return '错误'
        return ''
    # 填空/解答：去掉明显是解析开头的尾巴，长度兜底
    s = re.split(r'(故选|故答案为|【解析】|【详解】|解析\s*[：:])', s)[0].strip()
    if len(s) < 1 or len(s) > 400:
        return ''
    if len(norm(s)) < 1:
        return ''
    return s


def main():
    rows = list(csv.DictReader(open(LIST, encoding='utf-8-sig')))
    c = sqlite3.connect('data/app.db', timeout=60)
    c.row_factory = sqlite3.Row

    tot_pair = 0
    filled_pair = 0
    fill_q = 0
    skip_kind = skip_sim = skip_has = skip_clean = 0
    plan = []

    def build(tid, sid):
        nonlocal skip_kind, skip_sim, skip_has, skip_clean
        tqs = [dict(q) for q in c.execute(
            'SELECT id,seq,qtype,stem,answer,norm_stem FROM questions WHERE resource_id=? ORDER BY seq', (tid,))] \
            if False else [dict(q) for q in c.execute(
                'SELECT id,seq,qtype,stem,answer FROM questions WHERE resource_id=? ORDER BY seq', (tid,))]
        sqs = [dict(q) for q in c.execute(
            'SELECT seq,qtype,stem,answer FROM questions WHERE resource_id=? ORDER BY seq', (sid,))]
        if not tqs or not sqs:
            return []
        # 源题按 norm 建索引
        src_by_norm = {}
        for s in sqs:
            if (s['answer'] or '').strip():
                src_by_norm.setdefault(norm(s['stem'])[:200], []).append(s)
        got = []
        used = set()
        for t in tqs:
            if (t['answer'] or '').strip():
                skip_has += 1
                continue
            tn = norm(t['stem'])[:200]
            if len(tn) < MINLEN:
                continue
            cand = None
            exact = [s for s in src_by_norm.get(tn, []) if s['qtype'] == t['qtype']]
            if exact:
                cand = exact[0]
            else:
                # 相似度：只在同题型、题干长度接近的源题里找
                best, second, best_s = 0.0, 0.0, None
                for s in sqs:
                    if s['qtype'] != t['qtype'] or not (s['answer'] or '').strip():
                        continue
                    sn = norm(s['stem'])[:200]
                    if abs(len(sn) - len(tn)) > max(40, len(tn) * 0.5):
                        continue
                    r = difflib.SequenceMatcher(None, tn, sn).ratio()
                    if r > best:
                        best, second, best_s = r, best, s
                    elif r > second:
                        second = r
                if best >= SIM and best - second >= 0.12:
                    cand = best_s
                elif best > 0:
                    skip_sim += 1
                    continue
            if not cand:
                continue
            if cand['qtype'] != t['qtype']:
                skip_kind += 1
                continue
            a = clean_answer(t['qtype'], cand['answer'])
            if not a:
                skip_clean += 1
                continue
            if cand['seq'] in used:
                continue
            used.add(cand['seq'])
            got.append((t['id'], a, (t['stem'] or '')[:30], (cand['answer'] or '')[:30]))
        return got

    for r in rows:
        tid, sid = int(r['目标卷id']), int(r['源卷id'])
        got = build(tid, sid)
        tot_pair += 1
        if got:
            filled_pair += 1
            fill_q += len(got)
            plan.append((tid, r['目标卷名'][:38], got))

    print('配对 %d 对；能回填 %d 对（%.0f%%）；可填题 %d 道'
          % (tot_pair, filled_pair, 100.0 * filled_pair / max(tot_pair, 1), fill_q))
    print('跳过：已有答案 %d / 题干不像 %d / 题型不同 %d / 答案洗不出来 %d'
          % (skip_has, skip_sim, skip_kind, skip_clean))
    print('\n抽样 10 对（目标题干 → 填入答案）：')
    for tid, name, got in plan[:10]:
        print('  #%d %-38s %d 题' % (tid, name, len(got)))
        for g in got[:3]:
            print('      %-30s => %s' % (g[2].replace('\n', ' '), g[1][:40]))

    if MODE != 'run':
        print('\n（dry 预览，未写库。加 run 执行）')
        c.close()
        return

    import backup
    bk = backup.backup_once()
    print('\n已备份到 %s' % bk)
    n = 0
    with c:
        for tid, _n, got in plan:
            for qid, a, _s, _o in got:
                c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=? AND COALESCE(has_answer,0)=0',
                          (a, qid))
                n += 1
            row = c.execute('SELECT COUNT(*) a FROM questions WHERE resource_id=? AND has_answer=1', (tid,)).fetchone()
            c.execute('UPDATE resources SET answer_count=?, parse_status=? WHERE id=?',
                      (row['a'], 'parsed' if row['a'] else 'noanswer', tid))
    print('已写入 %d 道题' % n)
    c.close()


if __name__ == '__main__':
    main()
