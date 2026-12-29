# -*- coding: utf-8 -*-
"""D415：裂图回原始资料重裁 —— 按引用前缀 p<卷>_ 找到源卷，重抽源卷图到临时目录，
按文件名对上后拷进本题卷目录并改名。
用法：python _e23_recut.py --sample 3      # 试 3 个源卷，报命中率（不写库）
      python _e23_recut.py --apply
"""
import os, re, sys, json, time, shutil, sqlite3, argparse, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import textkit

IMG = re.compile(r'【IMG:([^】]*)】')
MEDIA = os.path.join('data', 'media')
TMP = os.path.join(MEDIA, '_e23tmp')
BAK = '_d413_img_bak'
PS = r'''
Add-Type -AssemblyName System.Drawing
$f = "%s"; $out = "%s"
$img = [System.Drawing.Image]::FromFile($f)
$bmp = New-Object System.Drawing.Bitmap($img.Width,$img.Height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::White)
$g.DrawImage($img,0,0,$img.Width,$img.Height)
$bmp.Save($out,[System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose();$bmp.Dispose();$img.Dispose()
'''


def to_png(src, dst):
    ps = PS % (src.replace('\\', '\\\\'), dst.replace('\\', '\\\\'))
    try:
        subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps],
                       capture_output=True, timeout=60)
        return os.path.exists(dst)
    except Exception:
        return False


def missing_refs(conn):
    rows = conn.execute("SELECT id, resource_id, answer FROM questions WHERE answer LIKE '%【IMG:%'").fetchall()
    jobs = {}
    for qid, rid, ans in rows:
        d = os.path.join(MEDIA, str(rid))
        for fn in IMG.findall(ans):
            base = os.path.splitext(fn)[0] + '.png'
            if os.path.exists(os.path.join(d, base)):
                continue
            m = re.match(r'p(\d+)_', fn)
            src = int(m.group(1)) if m else rid
            jobs.setdefault(src, []).append((qid, rid, fn, base))
    return rows, jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')
    rows, jobs = missing_refs(conn)
    print('裂图引用 %d，涉及源卷 %d' % (sum(len(v) for v in jobs.values()), len(jobs)))
    os.makedirs(TMP, exist_ok=True)
    srcs = sorted(jobs)
    if a.sample:
        srcs = srcs[:a.sample]

    stat = dict(vol=0, hit=0, miss=0, nofile=0)
    fixed = []           # (cur_rid, base) 已就位
    t0 = time.time()
    for i, src in enumerate(srcs, 1):
        r = conn.execute("SELECT path, ext FROM resources WHERE id=?", (src,)).fetchone()
        if not r or not r[0] or not os.path.exists(r[0]):
            stat['nofile'] += 1
            stat['miss'] += len(jobs[src])
            continue
        d = os.path.join(TMP, str(src))
        reuse = os.path.isdir(d) and len(os.listdir(d)) > 0
        if not reuse:
            os.makedirs(d, exist_ok=True)
            try:
                textkit.extract_text_lines(r[0], d, 'p%d' % src)
            except Exception as e:
                print('  卷%d 重抽失败 %s' % (src, e))
                stat['miss'] += len(jobs[src])
                continue
        stat['vol'] += 1
        files = os.listdir(d)
        pend = []      # 需要转换的 (fn, base, tmpdir)
        for qid, cur_r, fn, base in jobs[src]:
            if base in files:
                if a.apply:
                    dst = os.path.join(MEDIA, str(cur_r), base)
                    if not os.path.exists(dst):
                        try:
                            shutil.copyfile(os.path.join(d, base), dst)
                            fixed.append((cur_r, base))
                        except Exception:
                            stat['miss'] += 1
                            continue
                stat['hit'] += 1
            elif fn in files:
                pend.append(fn)
            else:
                stat['miss'] += 1
        if pend:
            def cv(fn):
                return fn, to_png(os.path.join(d, fn), os.path.join(d, os.path.splitext(fn)[0] + '.png'))
            with Pool(6) as pool:
                for fn, okc in pool.map(cv, pend):
                    if not okc:
                        stat['miss'] += 1
                        continue
                    stat['hit'] += 1
                    if a.apply:
                        base = os.path.splitext(fn)[0] + '.png'
                        for qid, cur_r, f2, b2 in jobs[src]:
                            if f2 == fn:
                                dst = os.path.join(MEDIA, str(cur_r), base)
                                if not os.path.exists(dst):
                                    try:
                                        shutil.copyfile(os.path.join(d, base), dst)
                                        fixed.append((cur_r, base))
                                    except Exception:
                                        pass
        if i % 10 == 0 or i == len(srcs):
            print('源卷 %d/%d  命中%d 未命中%d 无源文件%d  %.0fs'
                  % (i, len(srcs), stat['hit'], stat['miss'], stat['nofile'], time.time() - t0))
    print('抽样结论：%s' % stat)
    if not a.apply:
        print('(dry-run：未拷文件、未写库)')
        return

    # 改名
    plan = []
    for qid, rid, ans in rows:
        d = os.path.join(MEDIA, str(rid))
        ch = [False]

        def rep(m2):
            fn = m2.group(1)
            b = os.path.splitext(fn)[0] + '.png'
            if fn.lower().endswith(('.wmf', '.emf')) and os.path.exists(os.path.join(d, b)):
                ch[0] = True
                return '【IMG:%s】' % b
            return m2.group(0)
        new = IMG.sub(rep, ans)
        if ch[0] and new != ans:
            plan.append((qid, rid, ans, new))
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT id, answer FROM questions WHERE 0' % BAK)
    done = 0
    for qid, rid, old, new in plan:
        cur.execute('SELECT answer FROM questions WHERE id=?', (qid,))
        r = cur.fetchone()
        if not r or r[0] != old:
            continue
        cur.execute('INSERT INTO %s(id, answer) VALUES(?,?)' % BAK, (qid, old))
        cur.execute('UPDATE questions SET answer=? WHERE id=?', (new, qid))
        done += 1
    conn.commit()
    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '裂图重裁台账_%s.json' % ts)
    json.dump([dict(qid=q, rid=r, old=o, new=n) for q, r, o, n in plan],
              open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('改名落库 %d 题 → %s' % (done, fp))


if __name__ == '__main__':
    main()
