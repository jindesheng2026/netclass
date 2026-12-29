# -*- coding: utf-8 -*-
"""D408：人工看 29 卷里「能判定」的部分落库（字段级，不动题干/不动题号）

判定口径（写死）：
  替换（库坏→用沙盒值）：库值属于硬垃圾，且沙盒值是正常形态
    - choice：沙盒值必须是 A-D
    - fill/solve：沙盒值不能是单个选项字母、不能只是一张图
  清空（两边皆非答案）：库值属于「抄题干 / 含解析套话 / 选择题答案不是选项 / 判断题答案不是对错 / 填空答案过长」
  其余一律不动（含“只有图占位”的公式图答案、“解答题写成选项字母”疑似题型误判的）

用法：python _e14_apply.py [--dry] [--file xxx.json]
"""
import os, sys, json, glob, re, time, argparse, sqlite3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db

TAG = 'D408 人工看复核'
CHOICE = re.compile(r'^[A-DＡ-Ｄ]{1,4}$')
IMGONLY = re.compile(r'^(?:【IMG:[^】]+】[\s．。;；,，]*)+$')
HARD_CLEAR = ('抄题干', '含解析套话', '选择题答案不是选项', '判断题答案不是对错', '填空答案过长')


def can_replace(x):
    t, b = x['qtype'], re.sub(r'\s+', '', x['box'])
    if not b:
        return False
    if t == 'choice':
        return bool(CHOICE.match(b))
    if CHOICE.match(b) or IMGONLY.match(b):
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--file')
    a = ap.parse_args()
    p = a.file or sorted(glob.glob(r'data/export/replay_manualjudge_*.json'))[-1]
    d = json.load(open(p, encoding='utf-8'))

    plan = {}
    for v in d['vols']:
        for x in v['diffs']:
            act = None
            if x['cls'] == '库坏→可用沙盒' and can_replace(x):
                act = 'replace'
            elif x['cls'] == '两边都坏' and (x['lib_junk'] in HARD_CLEAR):
                act = 'clear'
            if act:
                plan.setdefault(v['id'], []).append(dict(x, act=act))
    nrep = sum(1 for v in plan.values() for x in v if x['act'] == 'replace')
    nclr = sum(1 for v in plan.values() for x in v if x['act'] == 'clear')
    print('可处置 %d 条 / %d 卷（替换 %d，清空 %d）' % (nrep + nclr, len(plan), nrep, nclr))

    conn = sqlite3.connect(_db.DB_PATH)
    conn.execute('PRAGMA busy_timeout=900000')
    applied, skipped = 0, 0
    ledger = []
    for rid, items in plan.items():
        if not a.dry:
            bak = '_d408_%d_bak' % rid
            conn.execute('DROP TABLE IF EXISTS "%s"' % bak)
            conn.execute('CREATE TABLE "%s" AS SELECT id,seq,src_seq,answer,has_answer,txt_reason '
                         'FROM questions WHERE resource_id=?' % bak, (rid,))
        for x in items:
            row = conn.execute('SELECT id,answer FROM questions WHERE resource_id=? AND (src_seq=? OR seq=?)',
                               (rid, x['src_seq'], x['src_seq'])).fetchone()
            if not row:
                skipped += 1
                ledger.append({'rid': rid, 'src_seq': x['src_seq'], 'act': 'notfound'})
                continue
            qid, cur = row
            if re.sub(r'\s+', ' ', cur or '').strip() != re.sub(r'\s+', ' ', x['lib']).strip():
                skipped += 1
                ledger.append({'rid': rid, 'src_seq': x['src_seq'], 'act': 'changed_elsewhere', 'now': cur[:40]})
                continue
            if x['act'] == 'replace':
                newa, newha = x['box'], 1
                reason = '%s：原值 %s → 沙盒值 %s' % (TAG, x['lib'][:40], x['box'][:40])
            else:
                newa, newha = '', 0
                reason = '%s：两边皆非答案（库=%s / 盒=%s），清空待补' % (TAG, x['lib'][:30], x['box'][:20])
            if not a.dry:
                conn.execute('UPDATE questions SET answer=?, has_answer=?, txt_reason=? WHERE id=?',
                             (newa, newha, reason, qid))
            applied += 1
            ledger.append({'rid': rid, 'qid': qid, 'src_seq': x['src_seq'], 'act': x['act'],
                           'qtype': x['qtype'], 'old': x['lib'], 'new': newa})
    if not a.dry:
        conn.commit()
    conn.close()
    ts = time.strftime('%Y%m%d_%H%M')
    out = os.path.join('data', 'export', '答案人工看处置台账_%s.json' % ts)
    json.dump({'at': ts, 'file': p, 'applied': applied, 'skipped': skipped,
               'vols': len(plan), 'ledger': ledger}, open(out, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('落库 %d 条，跳过 %d 条；台账 %s%s' % (applied, skipped, out, '（dry-run 未写库）' if a.dry else ''))


if __name__ == '__main__':
    main()
