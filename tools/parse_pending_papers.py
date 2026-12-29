# -*- coding: utf-8 -*-
"""待解析「试卷类」doc/docx：备份 → 解析 → 写库（可续跑）
用法:
  python tools/parse_pending_papers.py plan        只出名单
  python tools/parse_pending_papers.py docx        只跑 docx（多进程）
  python tools/parse_pending_papers.py doc         只跑 doc（单进程，Word COM）
  python tools/parse_pending_papers.py backup      只做整库备份
"""
import os, sys, re, csv, json, time, sqlite3, traceback

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)

CSV = os.environ.get('JIN_PENDING_CSV') or 'data/pending_试卷_清单3.csv'
DONE = 'data/_pending_papers3_done.jsonl'
LOG = 'data/_pending_papers3.log'
BAK = 'data/app_before_pending2.db'


def load_done():
    s = set()
    if os.path.exists(DONE):
        for line in open(DONE, encoding='utf-8'):
            line = line.strip()
            if line:
                try: s.add(json.loads(line)['id'])
                except Exception: pass
    return s


def load_list(ext_filter=None):
    rows = []
    with open(CSV, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if ext_filter and r['ext'] != ext_filter:
                continue
            rows.append((int(r['id']), r['name'], r['path'], r['ext'], int(r['size'] or 0)))
    return rows


def worker(rid):
    t0 = time.time()
    try:
        import parser, db
        r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
        if not r or not os.path.exists(r['path']):
            return {'id': rid, 'status': 'failed', 'qs': [], 'msg': '源文件不存在', 'quality': 0, 'sec': 0}
        st, qs, msg, qu = parser.parse_resource(r)
        return {'id': rid, 'status': st, 'qs': qs, 'msg': (msg or '')[:300], 'quality': qu or 0,
                'sec': round(time.time() - t0, 1)}
    except Exception as e:
        return {'id': rid, 'status': 'failed', 'qs': [], 'msg': str(e)[:300], 'quality': 0,
                'sec': round(time.time() - t0, 1), 'tb': traceback.format_exc()[-400:]}


def save(res, info):
    import ingest
    ingest.save_questions(res['id'], res['qs'], res['status'], res['msg'], res['quality'],
                          ingest._difficulty(info[res['id']][1]))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'

    if mode == 'backup':
        src = sqlite3.connect('data/app.db'); dst = sqlite3.connect(BAK)
        with dst: src.backup(dst)
        dst.close(); src.close()
        print('备份完成 %s  %.0f MB' % (BAK, os.path.getsize(BAK) / 1e6))
        return

    rows = load_list({'docx': '.docx', 'doc': '.doc', 'pdf': '.pdf'}.get(mode))
    done = load_done()
    todo = [r for r in rows if r[0] not in done]
    info = {r[0]: r for r in rows}
    print('== %s == 目标 %d 卷，已完成 %d，待跑 %d' % (mode, len(rows), len(rows) - len(todo), len(todo)))
    if mode == 'plan':
        return
    if not todo:
        return

    logf = open(LOG, 'a', encoding='utf-8')
    donef = open(DONE, 'a', encoding='utf-8')
    logf.write('\n===== %s 开始 %s  %d 卷 =====\n' % (mode, time.strftime('%Y-%m-%d %H:%M:%S'), len(todo)))
    logf.flush()
    t0 = time.time()
    fin = {}
    nq = 0
    total = len(todo)

    def handle(n, res):
        nonlocal nq
        try:
            save(res, info)
        except Exception as e:
            res['status'] = 'write_fail'; res['msg'] = str(e)[:160]
        rec = {'id': res['id'], 'status': res['status'], 'nq': len(res['qs']), 'sec': res['sec'],
               'msg': res['msg'][:160]}
        donef.write(json.dumps(rec, ensure_ascii=False) + '\n'); donef.flush()
        fin[res['status']] = fin.get(res['status'], 0) + 1
        nq += len(res['qs'])
        if n % 25 == 0 or n == total:
            el = time.time() - t0
            spd = n / el if el else 0
            line = ('[%d/%d] %.2f卷/秒 已用%.1f分 剩约%.1f分 | %s | 题 %d'
                    % (n, total, spd, el / 60, (total - n) / spd / 60 if spd else 0,
                       ' '.join('%s %d' % kv for kv in sorted(fin.items())), nq))
            print(line, flush=True); logf.write(line + '\n'); logf.flush()

    if mode in ('docx', 'pdf'):
        from concurrent.futures import ProcessPoolExecutor, as_completed
        nproc = 12 if mode == 'docx' else 6
        with ProcessPoolExecutor(nproc) as ex:
            futs = {ex.submit(worker, r[0]): r[0] for r in todo}
            for n, fu in enumerate(as_completed(futs), 1):
                try: res = fu.result()
                except Exception as e:
                    res = {'id': futs[fu], 'status': 'failed', 'qs': [], 'msg': '子进程异常' + str(e)[:120],
                           'quality': 0, 'sec': 0}
                handle(n, res)
    else:
        for n, r in enumerate(todo, 1):
            handle(n, worker(r[0]))

    el = time.time() - t0
    s = ('===== %s 完成 用时 %.1f 分钟 | %s | 总题 %d ====='
         % (mode, el / 60, ' '.join('%s %d' % kv for kv in sorted(fin.items())), nq))
    print(s); logf.write(s + '\n'); logf.close(); donef.close()


if __name__ == '__main__':
    main()
