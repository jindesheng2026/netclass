# -*- coding: utf-8 -*-
"""收尾守护：等合并解析进程结束 → 自动归档到 D 盘 → 出报告。

  python tools/auto_finish.py <解析进程PID>

日志：data/_auto_finish.log
报告：data/export/物理数学_解析归档_报告_<日期>.md
"""
import os, sys, time, json, sqlite3, subprocess, datetime

ROOT = r"E:\jin\netclass"
PY = r"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe"
os.chdir(ROOT)
LOG = os.path.join(ROOT, 'data', '_auto_finish.log')


def log(msg):
    line = '[%s] %s' % (datetime.datetime.now().strftime('%H:%M:%S'), msg)
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def alive(pid):
    import psutil
    try:
        p = psutil.Process(pid)
        return p.is_running() and p.status() != 'zombie'
    except Exception:
        return False


def stat():
    db = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
    db.row_factory = sqlite3.Row
    out = {}
    for s in ('物理', '数学'):
        d = {}
        for r in db.execute("""select parse_status st, count(*) n, sum(question_count) q, sum(answer_count) a
                               from resources where subject=? group by 1""", (s,)):
            d[r['st']] = (r['n'], r['q'] or 0, r['a'] or 0)
        out[s] = d
    return out


def run(cmd, tag):
    log('开始 %s' % tag)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout or '')[-4000:]
    with open(os.path.join(ROOT, 'data', '_auto_%s.log' % tag), 'w', encoding='utf-8') as f:
        f.write(out + '\n' + (p.stderr or ''))
    log('%s 结束 rc=%s：%s' % (tag, p.returncode, out.strip().splitlines()[-1] if out.strip() else ''))
    return out


def main():
    pid = int(sys.argv[1])
    log('守护启动，等待解析进程 %d' % pid)
    while alive(pid):
        time.sleep(30)
    log('解析进程已结束，等 10 秒收尾')
    time.sleep(10)

    st = stat()
    for s, d in st.items():
        log('%s 状态: %s' % (s, d))

    run([PY, 'tools/archive_batch.py', '--run'], '归档初中批')

    now = datetime.datetime.now().strftime('%Y%m%d')
    rep = os.path.join(ROOT, 'data', 'export', '物理数学_解析归档_报告_%s.md' % now)
    os.makedirs(os.path.dirname(rep), exist_ok=True)
    L = ['# 物理 / 数学 全量解析与归档报告（%s）' % datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), '']
    L.append('## 入库状态')
    L.append('')
    L.append('| 科目 | 状态 | 卷数 | 题数 | 有答案 |')
    L.append('|---|---|---|---|---|')
    for s, d in st.items():
        for k in ('parsed', 'noanswer', 'scanned', 'failed', 'pending', 'skipped'):
            if k in d:
                n, q, a = d[k]
                L.append('| %s | %s | %d | %d | %d |' % (s, k, n, q, a))
    L.append('')
    L.append('## 归档')
    L.append('')
    for tag, f in (('本批初中卷', 'data/_auto_归档初中批.log'),):
        p = os.path.join(ROOT, f)
        tail = ''
        if os.path.exists(p):
            lines = [x for x in open(p, encoding='utf-8').read().splitlines() if x.strip()]
            tail = ' / '.join(lines[-3:])
        L.append('- %s：%s' % (tag, tail or '（见日志）'))
    L.append('')
    L.append('目标根目录：`D:\\资料库\\01 教学资源\\初中\\<年级>\\<学科>\\<类别>\\<城市或版本>\\`')
    L.append('只归档有标准答案的试卷；讲义、教辅整书、答题卡、扫描件、无答案卷一律不归档。')
    L.append('清单：`data/export/归档清单_初中批.csv`')
    open(rep, 'w', encoding='utf-8').write('\n'.join(L))
    log('报告已生成 %s' % rep)


if __name__ == '__main__':
    main()
