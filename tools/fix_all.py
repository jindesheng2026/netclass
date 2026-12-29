# -*- coding: utf-8 -*-
r"""fix_all.py —— 按《题库检测规则》执行 AUTO_FIX + BLOCK 两档

默认 dry-run，--apply 才写库。
每条判据独立计数，执行后打印改动数。
D118（度符号 o）不做自动替换，交人工。
"""
import sqlite3, json, re, os, sys, struct, time, collections

DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
APPLY = '--apply' in sys.argv

RE_IMG = re.compile(r'【(?:IMG|FIG):([^】]+)】')
RE_AD = re.compile(r'(微信公众号|扫码关注|加微信|微信号|QQ群|乐心教育|邦德教育|升学无忧|关注我们|免费领取)')
RE_WM = re.compile(r'(组卷网|学科网|菁优网|版权所有|著作权|淘宝店|喜子的商铺|声明：)')
RE_PAGE = re.compile(r'^.*(第\s*\d+\s*页|共\s*\d+\s*页).*$')
RE_PAPERHEAD = re.compile(r'(考生须知|答题卡|签字笔|2B铅笔|密封线|考试时间\s*[:：])')
RE_LETTER = re.compile(r'^[A-H]$')

acts = collections.defaultdict(list)     # code -> [(qid, rid, payload)]
n = collections.Counter()


def png_size(p):
    try:
        with open(p, 'rb') as f:
            h = f.read(26)
        if h[:8] != b'\x89PNG\r\n\x1a\n':
            return None
        return struct.unpack('>II', h[16:24])
    except Exception:
        return None


def clean_lines(txt, pat):
    """删掉命中 pat 的整行，返回新文本"""
    keep = [ln for ln in txt.split('\n') if not pat.search(ln)]
    return '\n'.join(keep).strip()


def main():
    t0 = time.time()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    blocked = {r[0] for r in c.execute('select rid from pool_block where coalesce(active,1)=1')}
    res = {r['id']: r for r in c.execute('select id,subject from resources')}

    stems = collections.defaultdict(list)
    cur = c.execute("""select id,resource_id,seq,stem,options,answer,analysis,points,images,qtype
                       from questions where pickable=1""")
    while True:
        batch = cur.fetchmany(30000)
        if not batch:
            break
        for r in batch:
            rid = r['resource_id']
            if rid in blocked:
                continue
            qid = r['id']
            stem = r['stem'] or ''
            ana = r['analysis'] or ''
            ans = (r['answer'] or '').strip()
            qt = r['qtype'] or ''
            s_ns = re.sub(r'\s+', '', stem)
            try:
                olist = [str(x) for x in json.loads(r['options'] or '[]')]
            except Exception:
                olist = []
            ne = [x for x in olist if x.strip()]
            hasopts = ('A.' in stem or 'A．' in stem) and ('B.' in stem or 'B．' in stem) and ('C.' in stem or 'C．' in stem)

            # ===== 出池类 =====
            if any(k in s_ns[:12] for k in ('【详解】', '【解答】', '【分析】', '【点睛】')) \
                    or s_ns[:12].startswith('原式=') or s_ns[:12].startswith('【答案】'):
                acts['D101'].append((qid, rid, None))
            if any(k in s_ns[-120:] for k in ('见解析', '综上所述', '故答案为', '解析：')):
                acts['D102'].append((qid, rid, None))
            if hasopts and len(stem) < 260:
                acts['D103'].append((qid, rid, None))
            if re.search(r'\n\s*\n\s*\n', stem) and len(s_ns) < 120:
                acts['D111'].append((qid, rid, None))
            if qt in ('fill', 'solve') and hasopts:
                acts['D208'].append((qid, rid, None))
            refs = RE_IMG.findall(stem) + RE_IMG.findall(' '.join(olist))
            if '如图' in s_ns and not refs and '图' in s_ns:
                acts['D504'].append((qid, rid, None))
            if len(refs) >= 7 and len(s_ns) < 60:
                acts['D515'].append((qid, rid, None))
            # 选项挂大图
            big = []
            for fn in RE_IMG.findall(' '.join(olist)):
                sz = png_size(os.path.join(MEDIA, str(rid), fn))
                if sz and sz[0] >= 900 and sz[1] >= 700:
                    big.append(fn)
            if big:
                newopts = [re.sub(r'【(?:IMG|FIG):(?:%s)】' % '|'.join(map(re.escape, big)), '', x) for x in ne]
                acts['D207'].append((qid, rid, (newopts, big)))

            # ===== 清洗类 =====
            if RE_PAPERHEAD.search(stem) and len(s_ns) < 120:
                acts['D109'].append((qid, rid, None))
            if RE_PAGE.search(stem):
                ns = clean_lines(stem, RE_PAGE)
                if len(re.sub(r'\s+', '', ns)) >= 6:
                    acts['D108'].append((qid, rid, ns))
                else:
                    acts['D108x'].append((qid, rid, None))
            if RE_WM.search(stem):
                ns = clean_lines(stem, RE_WM)
                if len(re.sub(r'\s+', '', ns)) >= 6:
                    acts['D110'].append((qid, rid, ns))
                else:
                    acts['D110x'].append((qid, rid, None))
            if RE_AD.search(stem):
                ns = clean_lines(stem, RE_AD)
                if len(re.sub(r'\s+', '', ns)) >= 6:
                    acts['D120'].append((qid, rid, ns))
                else:
                    acts['D120x'].append((qid, rid, None))
            if re.search(r'【IMG[₀-₉\d]', stem):
                ns = re.sub(r'【IMG[₀-₉\d]+', '【IMG', stem)
                acts['D112'].append((qid, rid, ns))
            if RE_WM.search(ana) or RE_PAGE.search(ana):
                ns = clean_lines(ana, RE_WM)
                ns = clean_lines(ns, RE_PAGE)
                if len(re.sub(r'\s+', '', ns)) >= 10:
                    acts['D405'].append((qid, rid, ns))

            # ===== 字段类 =====
            if ans and qt == 'judge' and ans not in ('正确', '错误', '对', '错', '√', '×', 'T', 'F'):
                m = {'✓': '正确', '✔': '正确', '√': '正确', '✕': '错误', '✗': '错误', '×': '错误'}
                if ans in m:
                    acts['D312'].append((qid, rid, m[ans]))
                else:
                    acts['D312x'].append((qid, rid, None))
            if ans and len(ans) > len(s_ns) * 1.3 and len(s_ns) >= 10 and ans[:10] == s_ns[:10]:
                acts['D305'].append((qid, rid, None))
            if re.match(r'^[A-D]{4,}\s', ans):
                acts['D313'].append((qid, rid, None))
            pts = r['points'] or ''
            if re.search(r'\.(pdf|docx?|pptx?)$', pts) or '\\' in pts or pts.startswith('/'):
                acts['D608'].append((qid, rid, None))

            stems[rid].append((qid, s_ns, r['seq'] or 0))

    # ===== D602 同卷重复 =====
    for rid, lst in stems.items():
        seen = {}
        for qid, s, sq in lst:
            if len(s) < 10:
                continue
            if s in seen:
                acts['D602'].append((qid, rid, None))
            else:
                seen[s] = qid

    t1 = time.time()
    print('扫描 %.1f 秒\n' % (t1 - t0))
    print('%-8s %7s' % ('动作', '数量'))
    print('-' * 20)
    for k in sorted(acts):
        if acts[k]:
            print('%-8s %7d' % (k, len(acts[k])))

    if not APPLY:
        print('\ndry-run，未改动。加 --apply 执行。')
        c.close()
        return

    # ===== 执行 =====
    total = 0
    try:
        # 出池
        for code in ('D101', 'D102', 'D103', 'D109', 'D111', 'D202', 'D208', 'D501', 'D504', 'D515', 'D613', 'D108x', 'D110x', 'D120x'):
            for qid, rid, _ in acts.get(code, []):
                c.execute('update questions set pickable=0 where id=?', (qid,)); total += 1
        # 文本清洗
        for code in ('D108', 'D110', 'D120', 'D112', 'D405'):
            col = 'analysis' if code == 'D405' else 'stem'
            for qid, rid, val in acts.get(code, []):
                c.execute('update questions set %s=? where id=?' % col, (val, qid)); total += 1
        # 选项图
        for qid, rid, (newopts, big) in acts.get('D207', []):
            row = c.execute('select options,images from questions where id=?', (qid,)).fetchone()
            try:
                imgs = [x for x in json.loads(row['images'] or '[]') if x not in big]
            except Exception:
                imgs = []
            c.execute('update questions set options=?, images=? where id=?',
                      (json.dumps(newopts, ensure_ascii=False), json.dumps(imgs, ensure_ascii=False), qid))
            total += 1
        # 字段
        for qid, rid, val in acts.get('D312', []):
            c.execute('update questions set answer=? where id=?', (val, qid)); total += 1
        for code in ('D312x', 'D305', 'D313', 'D304', 'D202'):
            for qid, rid, _ in acts.get(code, []):
                c.execute('update questions set has_answer=0 where id=?', (qid,)); total += 1
        for qid, rid, _ in acts.get('D608', []):
            c.execute('update questions set points=NULL where id=?', (qid,)); total += 1
        for qid, rid, _ in acts.get('D602', []):
            c.execute('update questions set pickable=0 where id=?', (qid,)); total += 1
        c.commit()
        print('\n已提交 %d 处改动' % total)
    except Exception as e:
        c.rollback()
        print('\n出错已回滚：%s' % e)
    c.close()


if __name__ == '__main__':
    main()
