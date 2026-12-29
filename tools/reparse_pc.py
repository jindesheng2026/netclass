# -*- coding: utf-8 -*-
"""初中物理/化学 全量重解析：多进程解析 + 主进程批量写库

用法:
    python tools/reparse_pc.py            # 开跑（自动续跑）
    python tools/reparse_pc.py --plan     # 只出名单与规模，不跑
进度记录: data/_reparse_pc_done.jsonl（每卷一行，可断点续跑）
"""
import os
import sys
import json
import time
import sqlite3
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, '.')

W = ("stage='初中' AND subject IN ('物理','化学') AND dup_of IS NULL "
     "AND parse_status != 'scanned'")
DONE_FILE = 'data/_reparse_pc_done.jsonl'
LOG_FILE = 'data/_reparse_pc.log'
WORKERS = 12


def load_done():
    done = set()
    if os.path.exists(DONE_FILE):
        with open(DONE_FILE, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    done.add(json.loads(line)['id'])
                except Exception:
                    pass
    return done


def workers_task(rid):
    """子进程：解析一卷，返回结果，不写库"""
    import db
    import parser
    t0 = time.time()
    try:
        r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
        if not r:
            return {'id': rid, 'status': 'failed', 'qs': [], 'msg': '资料不存在', 'quality': 0, 'sec': 0}
        r = dict(r)
        if not os.path.exists(r['path']):
            return {'id': rid, 'status': 'failed', 'qs': [], 'msg': '源文件不存在', 'quality': 0, 'sec': 0}
        status, qs, msg, quality = parser.parse_resource(r)
        return {'id': rid, 'status': status, 'qs': qs, 'msg': (msg or '')[:300],
                'quality': quality or 0, 'sec': round(time.time() - t0, 2)}
    except Exception as e:
        return {'id': rid, 'status': 'failed', 'qs': [], 'msg': str(e)[:300],
                'quality': 0, 'sec': round(time.time() - t0, 2),
                'tb': traceback.format_exc()[-500:]}


def main():
    plan_only = '--plan' in sys.argv
    conn = sqlite3.connect('data/app.db', timeout=60)
    conn.execute('PRAGMA journal_mode=WAL')
    rows = conn.execute(
        "SELECT id, name, ext, size, parse_status, question_count FROM resources WHERE " + W).fetchall()
    # 文件名/路径存在性过滤
    rows = [r for r in rows if os.path.exists(
        conn.execute('SELECT path FROM resources WHERE id=?', (r[0],)).fetchone()[0])]
    # 顺序：docx → pdf → doc → 图片/其他；同格式按体积升序（小卷先出量）
    order = {'.docx': 0, '.pdf': 1, '.doc': 2}
    rows.sort(key=lambda r: (order.get((r[2] or '').lower(), 3), r[3] or 0))
    ids = [r[0] for r in rows]
    info = {r[0]: r for r in rows}

    done = load_done()
    todo = [i for i in ids if i not in done]

    from collections import Counter
    cnt = Counter((info[i][2] or '').lower() for i in ids)
    print('== 初中物理/化学 重解析名单 ==')
    print('   目标卷数 %d，已完成 %d，待跑 %d' % (len(ids), len(ids) - len(todo), len(todo)))
    for k, v in sorted(cnt.items(), key=lambda z: -z[1]):
        print('     %-6s %5d' % (k, v))
    if plan_only:
        return

    import ingest
    from concurrent.futures import ProcessPoolExecutor, as_completed

    t_start = time.time()
    total = len(todo)
    fin = {'parsed': 0, 'noanswer': 0, 'scanned': 0, 'failed': 0}
    nq_all = 0
    logf = open(LOG_FILE, 'a', encoding='utf-8')
    logf.write('\n===== 开始 %s  待跑 %d 卷 =====\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), total))
    logf.flush()

    donef = open(DONE_FILE, 'a', encoding='utf-8')
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(workers_task, rid): rid for rid in todo}
        for n, fu in enumerate(as_completed(futs), 1):
            rid = futs[fu]
            try:
                res = fu.result()
            except Exception as e:
                res = {'id': rid, 'status': 'failed', 'qs': [], 'msg': '子进程异常:' + str(e)[:200],
                       'quality': 0, 'sec': 0}
            try:
                ingest.save_questions(rid, res['qs'], res['status'], res['msg'],
                                      res['quality'], ingest._difficulty(info[rid][1]))
                res['nq'] = len(res['qs'])
                res['nans'] = sum(1 for q in res['qs'] if q.get('has_answer'))
                fin[res['status']] = fin.get(res['status'], 0) + 1
                nq_all += len(res['qs'])
            except Exception as e:
                res['status'] = 'write_fail'
                res['msg'] = str(e)[:200]
                fin['failed'] = fin.get('failed', 0) + 1
            rec = {'id': rid, 'status': res['status'], 'nq': len(res['qs']),
                   'nans': res.get('nans', 0), 'sec': res['sec'], 'msg': res['msg'][:160]}
            donef.write(json.dumps(rec, ensure_ascii=False) + '\n')
            donef.flush()
            if n % 40 == 0 or n == total:
                el = time.time() - t_start
                spd = n / el if el else 0
                eta = (total - n) / spd / 60 if spd else 0
                line = ('[%d/%d %.1f%%] %.1f卷/秒 已用%.1f分 剩约%.1f分 | parsed %d noanswer %d scanned %d failed %d | 题 %d'
                        % (n, total, 100 * n / total, spd, el / 60, eta,
                           fin.get('parsed', 0), fin.get('noanswer', 0), fin.get('scanned', 0), fin.get('failed', 0), nq_all))
                print(line, flush=True)
                logf.write(line + '\n')
                logf.flush()
    donef.close()
    el = time.time() - t_start
    summary = ('===== 完成 %s 用时 %.1f 分钟 | parsed %d noanswer %d scanned %d failed %d | 总题 %d ====='
               % (time.strftime('%Y-%m-%d %H:%M:%S'), el / 60, fin.get('parsed', 0), fin.get('noanswer', 0),
                  fin.get('scanned', 0), fin.get('failed', 0), nq_all))
    print(summary)
    logf.write(summary + '\n')
    logf.close()


if __name__ == '__main__':
    main()
