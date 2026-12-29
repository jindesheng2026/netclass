# -*- coding: utf-8 -*-
"""D413 补图/补空（默认 dry-run，--apply 才写库）
依据：_e18_bind 的顺序绑定结果（第 k 个【答案】↔ 第 k 道题，仅 49 卷数量相等者）
只改 questions.answer，不动 stem；每题写前复核「库值仍等于台账里的旧值」。
用法：python _e19_fix.py            # dry
      python _e19_fix.py --apply    # 落库（建 _d413_<rid>_bak）
"""
import os, sys, re, json, glob, time, sqlite3, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _e15_truth import norm
from _e15_norm import canon

CACHE_DIR = os.path.join('data', 'export', '_e17_lines')
IMG = re.compile(r'【IMG:([^】]*)】')
STOP = ('【分析】', '【解析】', '【详解】', '【点睛】', '【解答】', '【点评】', '【答案】',
        '【变式', '【例', '【题型', '【小问')


def split_answers(text):
    out = []
    for piece in text.split('【答案】')[1:]:
        body = piece
        for k in STOP:
            if k == '【答案】':
                continue
            p = body.find(k)
            if p >= 0:
                body = body[:p]
        body = re.sub(r'[ \t]+', ' ', body).strip(' \u3000:：;；,，\n')
        lines = [l.strip() for l in body.split('\n')]
        while lines and (not lines[-1] or re.fullmatch(r'-?\d{1,4}', lines[-1])):
            lines.pop()
        out.append('\n'.join(lines).strip())
    return out


def to_png(s):
    def rep(m):
        fn = m.group(1)
        base, ext = os.path.splitext(fn)
        return '【IMG:%s.png】' % base if ext.lower() in ('.wmf', '.emf') else m.group(0)
    return IMG.sub(rep, s)


def related(a, b):
    """去图后文字的关系：b 为空视为可写；否则要求一方包含另一方（防绑错题）"""
    if not b:
        return True
    if not a:
        return False
    return a in b or b in a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    fp = a.json or sorted(glob.glob(os.path.join('data', 'export', '顺序绑定对账_*.json')))[-1]
    d = json.load(open(fp, encoding='utf-8'))
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')

    plan, skipped = [], {'无缓存': 0, '空答案': 0, '过短': 0, '过长': 0, '关系不符': 0, '无变化': 0}
    for v in d['vols']:
        rid = v['rid']
        cf = os.path.join(CACHE_DIR, '%d.json' % rid)
        if not os.path.exists(cf):
            skipped['无缓存'] += 1
            continue
        text = '\n'.join(json.load(open(cf, encoding='utf-8')))
        ans_list = split_answers(text)
        qs = conn.execute('SELECT id,seq,answer FROM questions WHERE resource_id=? ORDER BY seq',
                          (rid,)).fetchall()
        if len(ans_list) != len(qs):
            skipped['关系不符'] += 1
            continue
        for k, (qid, seq, lib) in enumerate(qs):
            lib = (lib or '').strip()
            tru = to_png(ans_list[k]).strip()
            core_new, core_lib = canon(IMG.sub('', tru)), canon(IMG.sub('', lib))
            if not core_new:
                skipped['空答案'] += 1
                continue
            if len(tru) > 400:
                skipped['过长'] += 1
                continue
            # A 类：原文没变，只是 wmf/emf 引用改成已转换好的 png（纯映射，零判断风险）
            if lib and canon(to_png(lib)) == canon(lib) and to_png(lib) != lib:
                plan.append(dict(rid=rid, qid=qid, seq=seq, old=lib, new=to_png(lib), why='A 仅改wmf→png'))
                continue
            if canon(lib) == canon(tru):
                skipped['无变化'] += 1
                continue
            # B 类：库值有文字、且是原卷答案的真子段 → 允许补全（有文字证据支撑）
            if core_lib and core_lib != core_new and core_lib in core_new:
                plan.append(dict(rid=rid, qid=qid, seq=seq, old=lib, new=tru, why='B 缺图/缺分支→补全'))
                continue
            # C/D 类：库空或库只剩图 —— 只凭「第k个」不足以下笔，只报告不写
            if not core_lib:
                skipped['库空或仅图-不动'] = skipped.get('库空或仅图-不动', 0) + 1
                continue
            skipped['关系不符'] += 1

    print('计划写入 %d 条' % len(plan))
    print('跳过：%s' % skipped)
    by = {}
    for p in plan:
        by[p['why']] = by.get(p['why'], 0) + 1
    print('分布：%s' % by)
    print('\n样例：')
    for p in plan[:8]:
        print(' 卷%s 题%s [%s]\n   旧=%r\n   新=%r' % (p['rid'], p['seq'], p['why'], p['old'][:70], p['new'][:90]))

    if not a.apply:
        print('\n(dry-run，未写库；加 --apply 落库)')
        ts = time.strftime('%Y%m%d_%H%M')
        p2 = os.path.join('data', 'export', '补图补空台账_dry_%s.json' % ts)
        json.dump(plan, open(p2, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('台账 →', p2)
        return

    ts = time.strftime('%Y%m%d_%H%M')
    cur = conn.cursor()
    done = 0
    for rid in sorted({p['rid'] for p in plan}):
        cur.execute('CREATE TABLE IF NOT EXISTS "_d413_%d_bak" AS SELECT * FROM questions WHERE resource_id=%d' % (rid, rid))
    for p in plan:
        cur.execute('SELECT answer FROM questions WHERE id=?', (p['qid'],))
        row = cur.fetchone()
        if not row or (row[0] or '').strip() != p['old']:
            continue
        cur.execute('UPDATE questions SET answer=? WHERE id=?', (p['new'], p['qid']))
        done += 1
    conn.commit()
    p3 = os.path.join('data', 'export', '补图补空台账_%s.json' % ts)
    json.dump(plan, open(p3, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('已写入 %d 条（计划 %d）；台账 → %s' % (done, len(plan), p3))
    conn.close()


if __name__ == '__main__':
    main()
