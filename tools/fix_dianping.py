# -*- coding: utf-8 -*-
"""定点补全「解析只剩【点评】/只剩最后一句」的题（24aq）

只更新 questions 的 analysis / answer 两列，不动 id、stem、options、images。
配对规则：同卷内 stem 前 16 字唯一命中 + seq 相差 <=3。
用法:
  python tools/fix_dianping.py --dry          # 只统计，不写库
  python tools/fix_dianping.py --run          # 写库（自动备份原值）
  python tools/fix_dianping.py --run --ext .docx
"""
import os, sys, json, time, sqlite3, argparse, re, traceback, multiprocessing as mp

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)

DB = os.path.join(ROOT, 'data', 'app.db')
BAK = os.path.join(ROOT, 'data', '_dianping_bak.json')
PENDING = os.path.join(ROOT, 'tools', '_dianping_pending.json')



WM = re.compile(r'声明|著作权属|不得复制|发布日期|jyresource|zujuan|编校出品|喜子的商铺')


def clean_wm(t):
    """写回前掐掉重解析又带回来的水印行（24ap），行内从水印词处截断保留前半句"""
    out = []
    for l in (t or '').split('\n'):
        m = WM.search(l)
        if m:
            head = l[:m.start()].strip(' 　.·，,；;')
            if head:
                out.append(head)
        else:
            out.append(l.strip())
    return '\n'.join(x for x in out if x)


def target_ids(conn, exts=('.docx', '.pdf')):
    """库内解析仅剩点评/过短的题，按卷聚合"""
    q = "SELECT q.resource_id, r.path, r.ext FROM questions q JOIN resources r ON r.id=q.resource_id " \
        "WHERE q.analysis LIKE '【点评】%' AND length(trim(q.analysis))<60"
    rows = conn.execute(q).fetchall()
    out = {}
    for rid, p, e in rows:
        if e not in exts:
            continue
        out.setdefault(rid, {'path': p, 'ext': e})
    return out


def _work(item):
    rid, info = item
    t0 = time.time()
    try:
        import db, parser
        r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
        if not r or not os.path.exists(r['path']):
            return {'id': rid, 'status': 'missing', 'res': []}
        st, qs, msg, qu = parser.parse_resource(r)
        res = [{'stem16': (x.get('stem') or '')[:16],
                'seq': x.get('seq'),
                'analysis': clean_wm((x.get('analysis') or '')[:1500]),
                'answer': (x.get('answer') or '')[:400]} for x in qs]
        return {'id': rid, 'status': st, 'nq': len(qs), 'res': res,
                'sec': round(time.time() - t0, 1)}
    except Exception as e:
        return {'id': rid, 'status': 'error', 'res': [], 'msg': '%s' % e,
                'tb': traceback.format_exc()[-300:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--ext', default='')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()

    exts = tuple(a.ext.split(',')) if a.ext else ('.docx', '.pdf')
    conn = sqlite3.connect(DB)
    tg = target_ids(conn, exts)
    items = sorted(tg.items())
    if a.limit:
        items = items[:a.limit]
    ph = ','.join(['?'] * len(exts))
    nt = conn.execute(
        "SELECT count(*) FROM questions q JOIN resources r ON r.id=q.resource_id "
        "WHERE q.analysis LIKE '【点评】%' AND length(trim(q.analysis))<60 "
        "AND r.ext IN (" + ph + ")", exts).fetchone()[0]
    print('待重解析卷 %d 份（%s），涉及题 %d 道' % (len(items), ','.join(exts), nt), flush=True)

    t0 = time.time()
    done = 0
    stats = {'vol': 0, 'pair': 0, 'upd_ana': 0, 'upd_ans': 0, 'nochange': 0, 'ambig': 0}
    bak, pend = [], []
    ex_show = []
    with mp.Pool(a.jobs) as pool:
        for out in pool.imap_unordered(_work, items):
            done += 1
            stats['vol'] += 1
            if out['status'] in ('error', 'missing'):
                pend.append({'id': out['id'], 'why': out['status'], 'msg': out.get('msg')})
                continue
            # 库内该卷现状
            rows = conn.execute(
                "SELECT id, seq, substr(stem,1,16), analysis, answer FROM questions "
                "WHERE resource_id=? ORDER BY seq", (out['id'],)).fetchall()
            by = {}
            for r in rows:
                by.setdefault(r[2], []).append(r)
            for q in out['res']:
                cand = by.get(q['stem16']) or []
                hit = [r for r in cand if abs((r[1] or 0) - (q['seq'] or 0)) <= 3]
                if len(hit) != 1:
                    if len(cand) > 1:
                        stats['ambig'] += 1
                        pend.append({'id': out['id'], 'stem16': q['stem16'], 'why': '同卷同前缀多解'})
                    continue
                stats['pair'] += 1
                qid, seq, s16, old_a, old_v = hit[0]
                new_a = q['analysis'] or ''
                new_v = q['answer'] or ''
                upd = {}
                # 解析：新比旧长出 20 字以上才换（防把有效内容换短）
                if len(new_a) >= len(old_a or '') + 20:
                    upd['analysis'] = new_a
                    stats['upd_ana'] += 1
                    if len(ex_show) < 6:
                        ex_show.append((qid, old_a or '', new_a))
                # 答案：只在原值为空/见解析/略 时补，且新值必须是短答案。
                # 绝不能因为「旧答案只有 1 个字」就覆盖——单选题字母、单位数答案（"2"、"5"）
                # 本身就是完整答案，2026-12-01 就因此把 1,061 道正确答案写成了【分析】正文。
                ov = (old_v or '').strip()
                bad_old = (not ov) or ('见解析' in ov) or (ov == '略')
                new_ok = (bool(new_v) and len(new_v) <= 20
                          and not new_v.startswith(('根据', '由', '先', '本题', '解：', '要解决', '（1）', '(1)'))
                          and '答：' not in new_v and '分析' not in new_v and '解答' not in new_v)
                if bad_old and new_ok and new_v != old_v:
                    upd['answer'] = new_v
                    stats['upd_ans'] += 1
                if not upd:
                    stats['nochange'] += 1
                    continue
                bak.append({'id': qid, 'analysis': old_a, 'answer': old_v})
                if a.run:
                    sets = ', '.join('%s=?' % k for k in upd)
                    conn.execute('UPDATE questions SET %s WHERE id=?' % sets,
                                 list(upd.values()) + [qid])
            if done % 50 == 0:
                print('  ...%d/%d 卷  配对%d 改解析%d 改答案%d  用时%.0fs' % (
                    done, len(items), stats['pair'], stats['upd_ana'], stats['upd_ans'],
                    time.time() - t0), flush=True)
    if a.run:
        conn.commit()
        tag = ''.join(x.replace('.', '') for x in exts)
        global BAK
        BAK = os.path.join(ROOT, 'data', '_dianping_bak_%s.json' % tag)
        json.dump(bak, open(BAK, 'w', encoding='utf-8'), ensure_ascii=False)
    conn.close()
    json.dump(pend[:800], open(PENDING, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n=== %s 完成 %.1f 分钟 ===' % ('写库' if a.run else '试跑(未写库)', (time.time() - t0) / 60))
    print('卷 %d，配对成功 %d 题，改解析 %d 题，补答案 %d 题，无需改 %d，多解跳过 %d' % (
        stats['vol'], stats['pair'], stats['upd_ana'], stats['upd_ans'],
        stats['nochange'], stats['ambig']))
    for qid, o, n in ex_show:
        print('  #%d  旧%d字→新%d字 | %s' % (qid, len(o), len(n), n.replace('\n', ' ')[:120]))
    if a.run:
        print('原值备份 %s（%d 条）' % (BAK, len(bak)))


if __name__ == '__main__':
    main()
