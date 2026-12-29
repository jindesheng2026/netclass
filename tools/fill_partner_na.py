# -*- coding: utf-8 -*-
"""给 noanswer 真试卷用同目录「解析版/教师版」补答案与解析
只写 answer / analysis / has_answer，不动 stem / options / images。
用法: python tools/fill_partner_na.py dry|run
"""
import os, sys, re, csv, json, shutil, threading, collections, subprocess

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, parser, textkit

LIST = 'data/noanswer_真试卷_465.csv'
TMP = os.path.join(ROOT, 'data', '_na_tmp')
OUT = 'data/noanswer_配对_清单.csv'
MISS = 'data/noanswer_配对_未配上.csv'
TAG = '465'
VER = re.compile(r'[（(【\[]?\s*(学生版|教师版|原卷版|解析版|答案版|含答案|无答案|答案|解析|word版|WORD版|精编版|精品解析|扫描版|图片版|可编辑|修订版)\s*[）)】\]]?')
VER2 = re.compile(r'^(精品解析|精品|解析)[:：]')
LEAD = re.compile(r'^(理解|知道|认识|掌握|会|能|了解|体会|感受|经历|通过)')


def key(fn):
    s = os.path.splitext(fn)[0]
    s = VER2.sub('', s); s = VER.sub('', s)
    return re.sub(r'[\s_\-—·（）()【】\[\]]', '', s)


def find_partner(path):
    d, fn = os.path.split(path)
    if not os.path.isdir(d):
        return None
    k = key(fn)
    if not k:
        return None
    cands = []
    for f in os.listdir(d):
        if f == fn or os.path.splitext(f)[1].lower() not in ('.doc', '.docx', '.pdf'):
            continue
        if key(f) == k:
            cands.append(f)
    if len(cands) != 1:
        return None if not cands else os.path.join(d, cands[0])
    return os.path.join(d, cands[0])


def key_of(stem):
    s = re.sub(r'【IMG[^】]*】', '', stem or '')
    s = re.sub(r'\s+', '', s)
    return s[:16]


def parse_partner(path, rid):
    """2026-12-02 改：配套解析放独立子进程，单卷 native 崩溃不再拖死整批"""
    media = os.path.join(TMP, str(rid))
    os.makedirs(media, exist_ok=True)
    outp = os.path.join(TMP, '%d.json' % rid)
    cmd = [sys.executable, os.path.join(ROOT, 'tools', '_partner_worker.py'),
           path, media, 'p%d' % rid, outp]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=300)
    except subprocess.TimeoutExpired:
        return None, '子进程超时300s'
    if not os.path.exists(outp):
        msg = (r.stderr or b'').decode('utf-8', 'ignore').replace(chr(10), ' ')[-90:]
        return None, '子进程退出 rc=%d %s' % (r.returncode, msg)
    try:
        return json.load(open(outp, encoding='utf-8')), None
    except Exception as e:
        return None, '结果读取失败:%s' % str(e)[:50]


def ans_ok(q, ans):
    a = (ans or '').strip()
    if not a or '见解析' in a or len(a) > 200:
        return '见解析' not in a and bool(a)
    if q.get('qtype') in ('choice', 'multi'):
        # 2026-12-02 收紧：答案必须整体是选项字母（可带分隔符），
        # 原来只数 A-D 出现次数，「B 解析：A.重复…」这类整段答案会被放过
        a2 = re.sub(r'[\s,，、;；/]', '', a.upper())
        if not re.fullmatch(r'[A-D]{1,4}', a2):
            return False
    return True


def main():
    global LIST, OUT, MISS, TAG
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    if '--list' in sys.argv:
        LIST = sys.argv[sys.argv.index('--list') + 1]
        tag = os.path.splitext(os.path.basename(LIST))[0]
        TAG = tag
        OUT = 'data/%s_配对_清单.csv' % tag
        MISS = 'data/%s_配对_未配上.csv' % tag
    rows = list(csv.DictReader(open(LIST, encoding='utf-8-sig')))
    if '--skip' in sys.argv:
        rows = rows[int(sys.argv[sys.argv.index('--skip') + 1]):]
    if '--limit' in sys.argv:
        rows = rows[:int(sys.argv[sys.argv.index('--limit') + 1])]
    tgt, miss, out, full = [], [], [], {}
    n_ok = 0
    for i, r in enumerate(rows, 1):
        rid = int(r['id']); name = r['name']; path = r['path']
        p = find_partner(path)
        if not p:
            miss.append({'rid': rid, 'name': name, 'why': '同目录无严格同名配套'})
            continue
        tqs, err = parse_partner(p, rid)
        if err or tqs is None:
            miss.append({'rid': rid, 'name': name, 'why': '配套解析失败:%s' % (err or '')}); continue
        if len(tqs) < 3:
            miss.append({'rid': rid, 'name': name, 'why': '配套只解出 %d 题' % len(tqs)}); continue
        mine = db.qall("SELECT id, seq, stem, options, qtype FROM questions WHERE resource_id=? ORDER BY seq", (rid,))
        used, got, got_ana = set(), 0, 0
        for q in mine:
            k = key_of(q['stem'])
            if len(k) < 8:
                continue
            hit = None
            for j, t in enumerate(tqs):
                if j in used:
                    continue
                if key_of(t.get('stem'))[:len(k)] == k:
                    hit = j; break
            if hit is None:
                continue
            used.add(hit)
            t = tqs[hit]
            ans = (t.get('answer') or '').strip()
            ana = (t.get('analysis') or '').strip()
            if not ans and not ana:
                continue
            if not ans_ok(q, ans):
                continue
            got += 1
            if ana:
                got_ana += 1
            full[str(q['id'])] = {'answer': ans, 'analysis': ana}
            out.append({'qid': q['id'], 'rid': rid, 'seq': q['seq'], 'name': name[:50],
                        '新答案': ans[:60], '新解析': ana[:60]})
        print('  %-46s 库内 %2d 题，配上 %2d（含解析 %2d）' % (name[:46], len(mine), got, got_ana), flush=True)
        if got:
            n_ok += 1
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['qid', 'rid', 'seq', 'name', '新答案', '新解析'])
        w.writeheader(); w.writerows(out)
    with open(MISS, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['rid', 'name', 'why'])
        w.writeheader(); w.writerows(miss)
    json.dump(full, open('data/_na_full.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('\n配上 %d 卷 / 可补 %d 题（含解析 %d），未配上 %d 卷' % (n_ok, len(out), sum(1 for o in out if len(o['新解析']) >= 20), len(miss)))
    shutil.rmtree(TMP, ignore_errors=True)

    if mode == 'run':
        # 质量门：该卷配上率 <30% 的不写——多是通用卷名（「高一上学期期末语文试题」）
        # 配到了别的学校同名卷，配上率低就是证据
        keep = set()
        for rid, n in collections.Counter(int(o['rid']) for o in out).items():
            t = db.q1('SELECT COUNT(*) c FROM questions WHERE resource_id=?', (rid,))['c']
            if n / max(1, t) >= 0.30:
                keep.add(rid)
        out = [o for o in out if int(o['rid']) in keep]
        _qids = {int(o['qid']) for o in out}
        full = {k: v for k, v in full.items() if int(k) in _qids}
        print('质量门 ≥30%% 后保留 %d 卷 %d 题' % (len(keep), len(out)))

        bak = []
        for qid in _qids:
            cur = db.q1('SELECT answer, analysis, has_answer FROM questions WHERE id=?', (qid,))
            if cur:
                bak.append({'id': qid, **dict(cur)})
        json.dump(bak, open('data/_na_bak_%s.json' % TAG, 'w', encoding='utf-8'), ensure_ascii=False)
        n = na = 0
        for qid, item in full.items():
            sets, args, has_ans = [], [], False
            if item['analysis']:
                sets.append('analysis=?'); args.append(item['analysis'])
            if item['answer'] and '见解析' not in item['answer']:
                sets.append('answer=?'); args.append(item['answer']); has_ans = True
            if not sets:
                continue
            # 2026-12-02 修：只补到解析、没补到答案的题不许标 has_answer=1，
            # 否则无答案的选择题会被当「可自动判分」推给组卷，学生交卷判不了分
            if has_ans:
                sets.append('has_answer=1')
            args.append(int(qid))
            db.execute('UPDATE questions SET %s WHERE id=?' % ','.join(sets), args)
            n += 1; na += 1 if item['analysis'] else 0
        print('写入 %d 题（带解析 %d），原值备份 data/_na_bak_%s.json' % (n, na, TAG))


if __name__ == '__main__':
    main()
