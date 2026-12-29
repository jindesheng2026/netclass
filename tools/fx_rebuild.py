# -*- coding: utf-8 -*-
u"""FX：数学卷 xaware 重建 —— 整卷替换题目，按 seq+题干前缀继承旧答案"""
import os, sys, sqlite3, json, re, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')
WM = re.compile(r'【IMG:([^】]+?)\.wmf】', re.I)


def k(s, n=12):
    return re.sub(r'\s+', '', s or '')[:n]


def norm_img(txt, imgs):
    if not txt:
        return u''
    if isinstance(txt, (list, tuple)):
        pngs = set(x.lower() for x in (imgs or []))
        def f(m):
            b = m.group(1)
            return u'【IMG:%s.png】' % b if (b.lower() + '.png') in pngs else m.group(0)
        return json.dumps([WM.sub(f, str(x)) if not isinstance(x, (dict, list)) else x for x in txt], ensure_ascii=False)
    pngs = set(x.lower() for x in (imgs or []))
    def f(m):
        b = m.group(1)
        return u'【IMG:%s.png】' % b if (b.lower() + '.png') in pngs else m.group(0)
    return WM.sub(f, str(txt))


def _stem_sim(a, b):
    u"""题干 2-gram Jaccard 相似度（去图标记/空白）"""
    IMG = re.compile(r'【(?:IMG|FIG):[^】]+】')

    def g(s):
        s = re.sub(r'\s+', '', IMG.sub(u'', s or u''))
        return set(s[i:i + 2] for i in range(max(0, len(s) - 1)))
    ga, gb = g(a), g(b)
    if not ga or not gb:
        return 1.0
    return len(ga & gb) / float(len(ga | gb))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--rids', default='')
    ap.add_argument('--patch', action='store_true',
                    help=u'只按 seq 覆盖题干/选项/图，不删不增题（防丢尾题）')
    ap.add_argument('--no-guard', action='store_true',
                    help=u'关闭题序一致性闸门（默认开启）')
    ap.add_argument('--guard-avg', type=float, default=0.5,
                    help=u'同 seq 题干平均相似度下限，低于则整卷拒绝（默认 0.5）')
    ap.add_argument('--guard-low', type=float, default=0.4,
                    help=u'低相似(<0.25)题占比上限，达到则整卷拒绝（默认 0.4）')
    a = ap.parse_args()
    import parser as P
    c = sqlite3.connect(DB, timeout=180); c.row_factory = sqlite3.Row
    if a.rids:
        rids = [int(x) for x in a.rids.split(',') if x.strip()]
    else:
        rids = []
        for x in c.execute("""SELECT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
            WHERE r.subject='数学' AND r.grade IN ('七年级','八年级','九年级') AND q.pickable=1
            AND r.ext='.pdf' GROUP BY q.resource_id"""):
            rids.append(x[0])
        # 只挑「末行符号扎堆」的卷
        keep = []
        for rid in rids:
            rows = c.execute("""SELECT stem FROM questions WHERE resource_id=? AND pickable=1 LIMIT 60""", (rid,)).fetchall()
            bad = 0
            tot = 0
            CJK = re.compile(u'[一-龥]')
            for r in rows:
                s = r['stem'] or u''
                tot += 1
                if '\n' in s:
                    last = s.rstrip().split('\n')[-1]
                    rr = len(CJK.findall(last)) / max(1, len(re.sub(u'\\s+', '', last)))
                    if len(re.sub(u'\\s+', '', last)) < 34 and rr < 0.35:
                        bad += 1
            if tot and bad / float(tot) >= 0.25:
                keep.append(rid)
        rids = keep
    if a.limit:
        rids = rids[:a.limit]
    print(u'待重建卷 %d%s' % (len(rids), u'（写库）' if a.apply else u'（dry）'), flush=True)
    now = datetime.datetime.now().isoformat(timespec='seconds')
    bak = '_fx_bak_%s' % datetime.date.today().strftime('%Y%m%d')
    if a.apply:
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, payload TEXT, at TEXT)' % bak)
    nv = nq = nans = 0
    for i, rid in enumerate(rids, 1):
        res = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
        if not res:
            continue
        try:
            qs = P.parse_resource(dict(res))[1] or []
        except Exception:
            continue
        old = c.execute('SELECT * FROM questions WHERE resource_id=?', (rid,)).fetchall()
        om = {}
        for r in old:
            om.setdefault(str(r['seq']), r)
        if not qs:
            continue
        ratio = len(qs) / float(len(old) or 1)
        if len(old) >= 3 and (ratio < 0.8 or ratio > 1.25):
            print(u'[skip] 卷%d 题数变化过大 %d->%d' % (rid, len(old), len(qs)), flush=True)
            continue
        same = abs(ratio - 1.0) <= 0.2
        # 题序一致性闸门：同 seq 题干相似度过低 → 重解析后题序偏移，整卷拒绝
        if not a.no_guard:
            sims = []
            for q in qs:
                o = om.get(str(q.get('seq')))
                if o is not None:
                    sims.append(_stem_sim(o['stem'], q.get('stem') or u''))
            if sims:
                avg = sum(sims) / len(sims)
                low = sum(1 for x in sims if x < 0.25)
                if avg < a.guard_avg or low >= max(1, int(len(sims) * a.guard_low)):
                    print(u'[skip] 卷%d 题序错位 avg=%.2f 低相似 %d/%d' % (
                        rid, avg, low, len(sims)), flush=True)
                    continue
        carry = 0
        for q in qs:
            o = om.get(str(q.get('seq')))
            if o is None:
                continue
            if not o['has_answer'] or not (o['answer'] or u'').strip():
                continue
            if same or k(o['stem']) == k(q.get('stem')):
                q['answer'] = o['answer']
                q['analysis'] = o['analysis'] or q.get('analysis')
                q['has_answer'] = 1
                carry += 1
        nv += 1; nq += len(qs); nans += sum(1 for q in qs if q.get('answer'))
        print(u'[%d/%d] 卷%d 旧 %d 题/新 %d 题，继承答案 %d' % (i, len(rids), rid, len(old), len(qs), carry), flush=True)
        if not a.apply:
            continue
        for r in old:
            c.execute('INSERT OR REPLACE INTO %s(qid,rid,payload,at) VALUES(?,?,?,?)' % bak,
                      (r['id'], rid, json.dumps(dict(r), ensure_ascii=False), now))
        if a.patch:
            om2 = {str(r['seq']): r for r in old}
            upd = 0
            for q in qs:
                o = om2.get(str(q.get('seq')))
                if o is None:
                    continue
                imgs = q.get('images') or []
                stem = norm_img(q.get('stem') or u'', imgs)
                opts = norm_img(q.get('options') or u'', imgs)
                c.execute('UPDATE questions SET stem=?, options=?, images=? WHERE id=?',
                          (stem, opts, json.dumps(imgs, ensure_ascii=False), o['id']))
                upd += 1
            c.commit()
            print(u'  patch 覆盖 %d 题（保留原 %d 题，不删不增）' % (upd, len(old)), flush=True)
            continue
        c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
        for q in qs:
            imgs = q.get('images') or []
            stem = norm_img(q.get('stem') or u'', imgs)
            opts = norm_img(q.get('options') or u'', imgs)
            ans = (q.get('answer') or u'')
            c.execute("""INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,points,score,
                images,has_answer,opts_bad,cond_bad,pickable,txt_bad,is_final)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,0,0,1,0,1)""",
                      (rid, q.get('seq'), q.get('qtype') or 'choice', stem, opts, ans[:400] if ans else u'',
                       (q.get('analysis') or u'')[:600],
                       json.dumps(q.get('points') or [], ensure_ascii=False) if isinstance(q.get('points'), list) else (q.get('points') or u''),
                       q.get('score') or 0, json.dumps(imgs, ensure_ascii=False), 1 if ans else 0))
        c.execute("""UPDATE resources SET question_count=(SELECT count(*) FROM questions WHERE resource_id=?),
            answer_count=(SELECT count(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
                  (rid, rid, rid))
        c.commit()
    print(u'\n汇总：卷 %d，题 %d，带答案 %d%s' % (nv, nq, nans, u'（已写库）' if a.apply else u'（dry）'))


if __name__ == '__main__':
    main()
