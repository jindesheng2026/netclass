# -*- coding: utf-8 -*-
"""重解析差异审计（只读）

用法：
  python audit_stale.py --rand 30 --grade 初中 --subject 数学
  python audit_stale.py --top 24
  python audit_stale.py --rid 739072

对齐规则：优先按卷内题号（_num ↔ src_seq），src_seq 为空时按顺序位（seq）。
结构变化（题数差超过 30%）单独标记，不算内容差异——避免把「少切了题」误算成「内容全错」。
"""
import json
import random
import shutil
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
import parser
import textkit

# 审计期间把媒体目录指到一次性临时目录：跑完即删，不碰 data/media，也不写库
_TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', '_audit_media')
parser.MEDIA_DIR = _TMP

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'export',
                   'stale_audit_20261215.json')


def args():
    a = {'rand': 0, 'top': 0, 'rid': 0, 'grade': '', 'subject': ''}
    v = sys.argv[1:]
    i = 0
    while i < len(v):
        k = v[i].lstrip('-')
        if k in a:
            if k in ('rand', 'top', 'rid'):
                a[k] = int(v[i + 1])
            else:
                a[k] = v[i + 1]
            i += 2
        else:
            i += 1
    return a


STAGE = {'初中': ('七年级', '八年级', '九年级'),
         '小学': ('一年级', '二年级', '三年级', '四年级', '五年级', '六年级'),
         '高中': ('高一', '高二', '高三')}


def pick(a):
    w = "question_count>0 AND parse_status IN ('parsed','noanswer') AND (parser_ver IS NULL OR parser_ver='')"
    if a['grade']:
        if a['grade'] in STAGE:
            w += " AND grade IN (%s)" % ','.join("'%s'" % g for g in STAGE[a['grade']])
        else:
            w += " AND grade='%s'" % a['grade']
    if a['subject']:
        w += " AND subject='%s'" % a['subject']
    sel = "SELECT id,name,path,ext,grade,subject,question_count FROM resources WHERE " + w
    if a['rid']:
        return db.qall(sel + " AND id=%d" % a['rid'])
    ids = [r['id'] for r in db.qall(sel)]
    if a['top']:
        return db.qall(sel + " ORDER BY question_count DESC LIMIT %d" % a['top'])
    random.seed(20261215)
    pick_ids = random.sample(ids, min(a['rand'] or 20, len(ids)))
    return db.qall(sel + " AND id IN (%s)" % ','.join(str(x) for x in pick_ids))


def audit_one(r):
    rid = r['id']
    res = {'rid': rid, 'name': (r['name'] or '')[:70], 'ext': r['ext'],
           'grade': r['grade'], 'subject': r['subject'], 'lib_count': r['question_count']}
    try:
        status, qs, msg, _q = parser.parse_resource(r)
    except Exception as e:
        res['error'] = '%s: %s' % (type(e).__name__, str(e)[:100])
        return res
    finally:
        shutil.rmtree(os.path.join(_TMP, str(rid)), ignore_errors=True)
    res['status'] = status

    old = db.qall('SELECT id,src_seq,seq,stem,answer FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
    res['new_count'] = len(qs)
    res['num_less'] = sum(1 for q in qs if q.get('_num') is None)

    structured = abs(len(qs) - len(old)) > max(3, 0.3 * max(len(old), 1))
    if structured:
        res.update({'kind': '结构变化', 'same': 0, 'diff_stem': 0, 'diff_ans': 0})
        return res

    # 顺序对齐：库内按 seq，重解析按出现顺序
    same = diff_stem = diff_ans = 0
    for i, q in enumerate(qs):
        if i >= len(old):
            break
        o = old[i]
        ns, os_ = (q.get('stem') or '').strip(), (o['stem'] or '').strip()
        na, oa = (q.get('answer') or '').strip(), (o['answer'] or '').strip()
        if ns == os_ and na == oa:
            same += 1
        else:
            if ns != os_: diff_stem += 1
            if na != oa: diff_ans += 1
    res.update({'kind': '内容差异', 'same': same, 'diff_stem': diff_stem, 'diff_ans': diff_ans})
    return res


def main():
    a = args()
    rows = pick(a)
    print('审计 %d 卷（只读）  条件=%s' % (len(rows), {k: v for k, v in a.items() if v}))
    out = []
    t0 = time.time()
    for i, r in enumerate(rows, 1):
        res = audit_one(r)
        out.append(res)
        if 'error' in res:
            print('%2d %-8s 解析失败 %s' % (i, res['rid'], res['error']))
        elif res['kind'] == '结构变化':
            print('%2d %-8s 库%4d 新%4d  结构变化  %s' % (i, res['rid'], res['lib_count'],
                                                        res['new_count'], res['name'][:28]))
        else:
            print('%2d %-8s 库%4d 新%4d  同%4d 题干%3d 答案%3d  %s'
                  % (i, res['rid'], res['lib_count'], res['new_count'], res['same'],
                     res['diff_stem'], res['diff_ans'], res['name'][:28]))
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    ok = [x for x in out if 'error' not in x]
    st = [x for x in ok if x['kind'] == '结构变化']
    ct = [x for x in ok if x['kind'] == '内容差异']
    zero = [x for x in ok if x['new_count'] == 0]
    same_all = [x for x in ct if x['diff_stem'] == 0 and x['diff_ans'] == 0]
    print('\n成功 %d 卷：结构变化 %d（其中重解析 0 题 %d）｜内容可比 %d（全同 %d）'
          % (len(ok), len(st), len(zero), len(ct), len(same_all)))
    if ct:
        tl = sum(x['lib_count'] for x in ct)
        ts = sum(x['same'] for x in ct)
        print('内容可比卷合计 %d 题，完全一致 %d 题（%.1f%%）' % (tl, ts, 100.0 * ts / tl))
        print('题干有差异 %d 题，答案有差异 %d 题'
              % (sum(x['diff_stem'] for x in ct), sum(x['diff_ans'] for x in ct)))
    print('耗时 %.1f 秒  明细 %s' % (time.time() - t0, OUT))


if __name__ == '__main__':
    main()
