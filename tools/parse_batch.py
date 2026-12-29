# -*- coding: utf-8 -*-
"""通用批量解析入库：按扩展名分档，docx/pdf 多进程、doc 走 Word COM
用法: python tools/parse_batch.py <清单.csv> [--docx-w 12] [--pdf-w 6] [--doc-w 3] [--plan]
清单列: id,name,path,ext,size
"""
import os, sys, csv, json, time, sqlite3, traceback

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)


def worker(rid):
    t0 = time.time()
    try:
        import parser, db
        r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
        if not r or not os.path.exists(r['path']):
            return {'id': rid, 'status': 'failed', 'qs': [], 'msg': '源文件不存在', 'quality': 0, 'sec': 0}
        st, qs, msg, qu = parser.parse_resource(r)
        return {'id': rid, 'status': st, 'qs': qs, 'msg': (msg or '')[:200], 'quality': qu or 0,
                'sec': round(time.time() - t0, 1)}
    except Exception as e:
        return {'id': rid, 'status': 'failed', 'qs': [], 'msg': str(e)[:200], 'quality': 0,
                'sec': round(time.time() - t0, 1), 'tb': traceback.format_exc()[-300:]}


def main():
    csv_path = sys.argv[1]
    arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    w_docx, w_pdf, w_doc = arg('--docx-w', 12), arg('--pdf-w', 6), arg('--doc-w', 3)
    plan_only = '--plan' in sys.argv

    tag = os.path.splitext(os.path.basename(csv_path))[0]
    DONE = 'data/_batch_done_%s.jsonl' % tag
    LOG = 'data/_batch_%s.log' % tag

    rows = list(csv.DictReader(open(csv_path, encoding='utf-8-sig')))
    info = {int(r['id']): (int(r['id']), r['name'], r['path'], r['ext'], int(r['size'] or 0)) for r in rows}
    done = set()
    if os.path.exists(DONE):
        for line in open(DONE, encoding='utf-8'):
            line = line.strip()
            if line:
                try: done.add(json.loads(line)['id'])
                except Exception: pass
    todo = [v for k, v in info.items() if k not in done]
    from collections import Counter
    print('清单 %d 卷，已完成 %d，待跑 %d  %s' % (len(rows), len(rows) - len(todo),
                                             len(todo), dict(Counter(r[3] for r in todo))))
    if plan_only or not todo:
        return

    import ingest
    from concurrent.futures import ProcessPoolExecutor, as_completed

    groups = [('.docx', w_docx), ('.pdf', w_pdf), ('.doc', w_doc)]
    logf = open(LOG, 'a', encoding='utf-8')
    donef = open(DONE, 'a', encoding='utf-8')
    logf.write('\n===== %s 开始 %s =====\n' % (tag, time.strftime('%Y-%m-%d %H:%M:%S')))
    logf.flush()
    fin = {}
    nq = 0
    t_all = time.time()
    total = len(todo)
    n = 0

    def handle(res):
        nonlocal nq, n
        try:
            ing = info[res['id']]
            ingest.save_questions(res['id'], res['qs'], res['status'], res['msg'], res['quality'],
                                  ingest._difficulty(ing[1]))
        except Exception as e:
            res['status'] = 'write_fail'; res['msg'] = str(e)[:160]
        donef.write(json.dumps({'id': res['id'], 'status': res['status'], 'nq': len(res['qs']),
                                'sec': res['sec'], 'msg': res['msg'][:160]}, ensure_ascii=False) + '\n')
        donef.flush()
        fin[res['status']] = fin.get(res['status'], 0) + 1
        nq += len(res['qs'])
        n += 1
        if n % 25 == 0 or n == total:
            el = time.time() - t_all
            spd = n / el if el else 0
            line = ('[%d/%d] %.2f卷/秒 已用%.1f分 剩约%.1f分 | %s | 题 %d'
                    % (n, total, spd, el / 60, (total - n) / spd / 60 if spd else 0,
                       ' '.join('%s %d' % kv for kv in sorted(fin.items())), nq))
            print(line, flush=True); logf.write(line + '\n'); logf.flush()

    for ext, wk in groups:
        batch = [r for r in todo if r[3] == ext]
        if not batch:
            continue
        print('-- %s %d 卷，%d 进程 --' % (ext, len(batch), wk), flush=True)
        with ProcessPoolExecutor(wk) as ex:
            futs = {ex.submit(worker, r[0]): r[0] for r in batch}
            for fu in as_completed(futs):
                try: res = fu.result()
                except Exception as e:
                    res = {'id': futs[fu], 'status': 'failed', 'qs': [], 'msg': '子进程异常' + str(e)[:100],
                           'quality': 0, 'sec': 0}
                handle(res)

    el = time.time() - t_all
    s = ('===== 完成 用时 %.1f 分钟 | %s | 总题 %d ====='
         % (el / 60, ' '.join('%s %d' % kv for kv in sorted(fin.items())), nq))
    print(s); logf.write(s + '\n'); logf.close(); donef.close()


if __name__ == '__main__':
    main()
