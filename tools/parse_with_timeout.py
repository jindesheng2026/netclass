# -*- coding: utf-8 -*-
"""带超时的批量解析调度：每卷一个独立子进程，超时即 kill 并记 failed
用法: python tools/parse_with_timeout.py <清单.csv> [--ext .doc] [--w 3] [--timeout 180]
"""
import os, sys, csv, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
PY = sys.executable


def main():
    csv_path = sys.argv[1]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    ext = arg('--ext', '.doc')
    w = int(arg('--w', '3'))
    tmo = int(arg('--timeout', '180'))
    tag = os.path.splitext(os.path.basename(csv_path))[0]
    DONE = 'data/_batch_done_%s.jsonl' % tag

    rows = [r for r in csv.DictReader(open(csv_path, encoding='utf-8-sig')) if r['ext'] == ext]
    done = set()
    if os.path.exists(DONE):
        for line in open(DONE, encoding='utf-8'):
            line = line.strip()
            if line:
                try: done.add(json.loads(line)['id'])
                except Exception: pass
    todo = [r for r in rows if int(r['id']) not in done]
    print('%s 共 %d 卷，待跑 %d，%d 并发，单卷超时 %ds' % (ext, len(rows), len(todo), w, tmo), flush=True)
    if not todo:
        return

    def run(r):
        rid = int(r['id'])
        t0 = time.time()
        try:
            p = subprocess.run([PY, 'tools/parse_one.py', str(rid)], cwd=ROOT,
                               capture_output=True, timeout=tmo, encoding='utf-8', errors='replace')
            out = (p.stdout or '').strip().splitlines()
            rec = json.loads(out[-1]) if out else {'id': rid, 'status': 'failed', 'nq': 0, 'msg': '无输出'}
        except subprocess.TimeoutExpired:
            rec = {'id': rid, 'status': 'failed', 'nq': 0, 'sec': tmo, 'msg': '超时 %ds' % tmo}
        except Exception as e:
            rec = {'id': rid, 'status': 'failed', 'nq': 0, 'msg': str(e)[:120]}
        rec['sec'] = rec.get('sec') or round(time.time() - t0, 1)
        return rec

    fin = {}
    nq = 0
    t_all = time.time()
    donef = open(DONE, 'a', encoding='utf-8')
    with ThreadPoolExecutor(w) as ex:
        futs = {ex.submit(run, r): r for r in todo}
        for n, fu in enumerate(as_completed(futs), 1):
            rec = fu.result()
            donef.write(json.dumps(rec, ensure_ascii=False) + '\n'); donef.flush()
            fin[rec['status']] = fin.get(rec['status'], 0) + 1
            nq += rec.get('nq', 0)
            if n % 25 == 0 or n == len(todo):
                el = time.time() - t_all
                print('[%d/%d] %.2f卷/秒 已用%.1f分 剩约%.1f分 | %s | 题 %d'
                      % (n, len(todo), n / el, el / 60, (len(todo) - n) / (n / el) / 60,
                         ' '.join('%s %d' % kv for kv in sorted(fin.items())), nq), flush=True)
    donef.close()
    print('完成 %s 用时 %.1f 分钟 | %s | 题 %d' % (ext, (time.time() - t_all) / 60,
                                              ' '.join('%s %d' % kv for kv in sorted(fin.items())), nq))


if __name__ == '__main__':
    main()
