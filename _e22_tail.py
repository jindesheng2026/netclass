# -*- coding: utf-8 -*-
"""D414 收尾：① 逐文件把 wmf/emf 转成 png（只转需要的那个文件，不扫目录）
        ② 把源卷的 png 拷到本题所在卷目录
        ③ 引用改名落库（备份 _d413_img_bak）
用法：python _e22_tail.py [--apply]
"""
import os, re, sys, json, time, shutil, sqlite3, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IMG = re.compile(r'【IMG:([^】]*)】')
MEDIA = os.path.join('data', 'media')
BAK = '_d413_img_bak'

PS = r'''
Add-Type -AssemblyName System.Drawing
$f = "%s"
$img = [System.Drawing.Image]::FromFile($f)
$out = "%s"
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
        r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps],
                           capture_output=True, timeout=60)
        return os.path.exists(dst)
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')
    rows = conn.execute("SELECT id, resource_id, answer FROM questions "
                        "WHERE answer LIKE '%.wmf】%' OR answer LIKE '%.emf】%'").fetchall()
    jobs = {}
    for qid, rid, ans in rows:
        d = os.path.join(MEDIA, str(rid))
        for fn in IMG.findall(ans):
            if not fn.lower().endswith(('.wmf', '.emf')):
                continue
            base = os.path.splitext(fn)[0] + '.png'
            if os.path.exists(os.path.join(d, base)):
                continue
            jobs[(rid, base)] = fn
    print('仍缺 png %d 个 / %d 卷' % (len(jobs), len({j[0] for j in jobs})))

    made = copied = fail = 0
    t0 = time.time()
    for n, ((rid, base), fn) in enumerate(sorted(jobs.items()), 1):
        cur_d = os.path.join(MEDIA, str(rid))
        src_d = None
        m = re.match(r'p(\d+)_', fn)
        if m:
            src_d = os.path.join(MEDIA, m.group(1))
        # 源：本题卷里的同名 wmf，或源卷里的同名 wmf/png
        cand_wmf = [p for p in [os.path.join(cur_d, fn), os.path.join(src_d, fn) if src_d else None] if p and os.path.exists(p)]
        cand_png = [p for p in [os.path.join(src_d, base) if src_d else None] if p and os.path.exists(p)]
        got = None
        if cand_png:
            got = cand_png[0]
        elif cand_wmf:
            dst_png = os.path.join(os.path.dirname(cand_wmf[0]), base)
            if a.apply and to_png(cand_wmf[0], dst_png):
                made += 1
                got = dst_png
            elif not a.apply:
                got = 'DRY'
        if not got:
            fail += 1
            continue
        if a.apply and got != 'DRY':
            dst = os.path.join(cur_d, base)
            if not os.path.exists(dst):
                try:
                    shutil.copyfile(got, dst)
                    copied += 1
                except Exception:
                    fail += 1
        if n % 100 == 0:
            print('处理 %d/%d  新转%d 拷贝%d 失败%d  %.0fs'
                  % (n, len(jobs), made, copied, fail, time.time() - t0))
    print('逐文件：新转 png %d、拷贝 %d、失败 %d' % (made, copied, fail))

    if not a.apply:
        print('(dry-run)')
        return
    # 改名
    plan = []
    for qid, rid, ans in rows:
        d = os.path.join(MEDIA, str(rid))
        ch = [False]

        def rep(m2):
            fn = m2.group(1)
            if fn.lower().endswith(('.wmf', '.emf')):
                base = os.path.splitext(fn)[0] + '.png'
                if os.path.exists(os.path.join(d, base)):
                    ch[0] = True
                    return '【IMG:%s】' % base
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
    fp = os.path.join('data', 'export', 'wmf补转台账_%s.json' % ts)
    json.dump([dict(qid=q, rid=r, old=o, new=n) for q, r, o, n in plan],
              open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('改名落库 %d 题（计划 %d）→ %s' % (done, len(plan), fp))


if __name__ == '__main__':
    main()
