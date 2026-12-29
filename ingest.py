# -*- coding: utf-8 -*-
"""索引与题库预热：扫描资料库、解析试卷入库"""
import os
import re
import sys
import json
import time
import threading
import traceback

import db
import catalog
import parser
import pick_rules
import dedupe
import diffscore
import answer_carry

# 入库前置质检（tools/qc.py）：解析完立即判定，坏卷整卷进闸，不再污染组卷池
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import qc as _qc

WARM_STATE = {'running': False, 'done': 0, 'target': 0, 'current': '', 'errors': 0, 'started': '', 'finished': ''}

DIFF_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'export')


def write_diff(rid, qs):
    """解析后与原卷对照（D192）：逐题导出「原卷题号 / 入库序号 / 题型 / 题干摘要 / 有无答案」，
    人工拿它跟原卷逐号核差异。文件覆盖写，一份卷一个。"""
    try:
        import csv
        os.makedirs(DIFF_DIR, exist_ok=True)
        fp = os.path.join(DIFF_DIR, '卷%d_对照.csv' % rid)
        with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['入库序号', '原卷题号', '题型', '题干摘要', '题干字数', '有无答案', '选项数'])
            for q in qs:
                w.writerow([q.get('seq') or '', q.get('_num') or '', q.get('qtype') or '',
                            (q.get('stem') or '')[:60].replace('\n', ' '),
                            len(q.get('stem') or ''),
                            '有' if q.get('has_answer') else '无',
                            len(q.get('options') or [])])
        return fp
    except Exception as e:
        print('[diff] 对照表写失败（不影响入库）:', e)
        return ''


def paper_check(qs):
    """轻量对照（D192）：只报重号和断号，返回一行摘要（正常返回空串）"""
    nums = [q.get('_num') for q in qs if isinstance(q.get('_num'), int)]
    if len(nums) < 3:
        return ''
    lo, hi = min(nums), max(nums)
    have = set(nums)
    dup = len(nums) - len(have)
    miss = [x for x in range(lo, hi + 1) if x not in have]
    warn = []
    if dup:
        warn.append('重号 %d 处' % dup)
    if miss and len(miss) <= max(3, (hi - lo + 1) // 6):
        warn.append('断号 %d 处' % len(miss))
    return '；'.join(warn)


def _stage_pending(conn, rid, qs, status, msg, quality, difficulty, dups):
    """查重命中：整卷挂起，等老师在 /teacher/review 决定是否入库（D165）"""
    r = conn.execute('SELECT name,subject,stage,grade,category FROM resources WHERE id=?', (rid,)).fetchone()
    conn.execute(
        'INSERT OR REPLACE INTO ingest_pending(rid,name,subject,stage,grade,category,nq,n_dup,dup_detail,'
        'payload,parse_status,parse_msg,quality,difficulty,status,created_at)'
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,'wait',?)",
        (rid, r['name'] if r else '', r['subject'] if r else '', r['stage'] if r else '',
         r['grade'] if r else '', r['category'] if r else '',
         len(qs), len(dups), json.dumps(dups, ensure_ascii=False),
         json.dumps(qs, ensure_ascii=False), status, msg, quality, difficulty,
         time.strftime('%Y-%m-%d %H:%M:%S')))
    conn.execute("UPDATE resources SET parse_status='review', parse_msg=?, question_count=0, answer_count=0 WHERE id=?",
                 ('待确认入库：%d 题与库中已有题重复' % len(dups), rid))


# 卷内同文去重（§105 的入库防线，2026-12-14）：同一份卷被读了两遍（原卷 + 答案版 /
# 正副两份排版），题就成对入库。判据与存量处置脚本 _dup_dry4.py 逐字一致，别改松：
#   1. 去 【IMG:…】 与全部空白后**全文严格相等**才算重复 —— 用前 80 字做键会把
#      「（1）…（2）…」分支不同的题误并（2026-12-14 实测 3 倍虚高）；
#   2. 大题引导语（计算下面各题/直接写出得数/解方程…）不进判重，否则板块标题被当成
#      重复题，正好砍掉它下面的一整套小题；
#   3. 归一化后 <25 字不进判重（短题干几乎全是引导语碎片）。
_DUP_LEAD = re.compile(
    r'(计算下面各题|直接写出得数|解方程|化简|计算：|求下列各|先化简|解答下列各题|填空|'
    r'选择|判断题|用简便方法计算|口算|看谁算得又对又快|列式计算|求未知数|脱式计算)')
_DUP_IMG = re.compile(r'【IMG:[^】]*】')


def _dup_norm(s):
    return re.sub(r'\s+', '', _DUP_IMG.sub('', s or ''))


def _dup_leak(stem, ans):
    """题干尾部直接写着答案（「…的坐标为 （2，﹣3）」这种）"""
    if not ans:
        return False
    a = _dup_norm(ans)
    if len(a) < 2:
        return False
    s = _dup_norm(stem)
    i = s.rfind(a)
    if i < 0:
        return False
    return bool(re.search(r'(为|是|等于|=|：|:)$', s[max(0, i - 8):i]))


def _same_rid_dedupe(qs):
    """同卷同文去重。返回 (保留的 qs, 丢掉题数, 回填次数)。

    保留优先：题干不泄答案者优先，再取 seq 最小；答案/解析/图片从组内回填到保留者。
    """
    groups, order = {}, []
    for i, q in enumerate(qs):
        n = _dup_norm(q.get('stem'))
        if len(n) < 25:
            continue
        if _DUP_LEAD.fullmatch(n[:24]) or (len(n) < 40 and _DUP_LEAD.search(n)):
            continue
        if n not in groups:
            groups[n] = []
            order.append(n)
        groups[n].append(i)
    drop, filled = set(), 0
    for n in order:
        idxs = groups[n]
        if len(idxs) < 2:
            continue
        safe = [i for i in idxs if not _dup_leak(qs[i].get('stem') or '', qs[i].get('answer') or '')]
        keep = min(safe or idxs, key=lambda i: (qs[i].get('seq') or 0, i))
        rest = [i for i in idxs if i != keep]
        kq = qs[keep]
        if not (kq.get('answer') or ''):
            for i in rest:
                if qs[i].get('answer'):
                    kq['answer'] = qs[i]['answer'];
                    kq['has_answer'] = 1
                    filled += 1
                    break
        if not (kq.get('analysis') or ''):
            for i in rest:
                if qs[i].get('analysis'):
                    kq['analysis'] = qs[i]['analysis']
                    filled += 1
                    break
        # 图只并进 images 清单、不往 stem 里插标记：文件不能被清理掉，但显示仍看 stem
        imgs = list(kq.get('images') or [])
        for i in rest:
            for f in (qs[i].get('images') or []):
                if f not in imgs:
                    imgs.append(f)
        if imgs:
            kq['images'] = imgs
        drop.update(rest)
    if not drop:
        return qs, 0, 0
    return [q for i, q in enumerate(qs) if i not in drop], len(drop), filled


def save_questions(rid, qs, status, msg, quality=0, difficulty='中', force=False):
    """写题入库。新卷首次入库先查重，命中重复则整卷挂起返回 'review'（D165）"""
    # 题干页脚行剥离（D252）：吸附让题块尾部变长后，「页」「专题 05 …（学生版）」
    # 「8.2 整式乘法 分层练习（解析版）」这类页脚/章节标题整行被拉进题干。
    # 入库前统一按行删掉（规则见 stemjunk；判据收窄，宁可漏删不误删）。
    try:
        import stemjunk
        for q in qs:
            _s = q.get('stem') or ''
            _nk = stemjunk.strip(_s)
            if _nk != _s:
                q['stem'] = _nk
    except Exception as _e:
        print('[stemjunk] 卷%d 剥离跳过：%s' % (rid, _e))
    n_ans = sum(1 for q in qs if q.get('has_answer', 1 if q['answer'] else 0))
    # 重解析保护（D202）：学生版本体没答案，答案靠「从教师版搬运」或老师手工补录写进来，
    # force 重解析会 DELETE 旧题，手工答案跟着蒸发（6192：20 题 14 答案 → 11 题 0 答案）。
    # 写库前按题干指纹拍快照，新题里题干一致却没答案的按原样回填。
    try:
        with db.db() as _c:
            _snap = answer_carry.snap(_c, rid)
        if _snap:
            _n = answer_carry.fill(qs, _snap)
            if _n:
                n_ans = sum(1 for q in qs if q.get('has_answer', 1 if q['answer'] else 0))
                # 解析器报的「有答案 N」是它自己切出来的，回填后已不准，按实际改掉
                msg = re.sub(r'有答案 \d+', '有答案 %d' % n_ans, msg)
                msg = '%s｜保留历史答案 %d 条' % (msg, _n)
                if status == 'noanswer' and n_ans:
                    status = 'parsed'
                print('[carry] 卷%d 回填历史答案 %d 条，现有答案 %d 条' % (rid, _n, n_ans))
    except Exception as _e:
        print('[carry] 卷%d 回填跳过：%s' % (rid, _e))
    # 闸门（D192）：整卷一道答案都抽不到 → 只登记、不写题。
    # 老师口径是「先确认有答案才入库」：无答案题的题面再干净也没法自动批改、没法讲评，
    # 写进库只是脏池。存量 15,170 份 noanswer 卷（21.4 万题）属历史遗留，不在本闸门范围内。
    if status == 'noanswer' and n_ans == 0 and not force:
        with db.db() as conn:
            conn.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
            dedupe.unregister_rid(conn, rid)
            conn.execute("UPDATE resources SET parse_status='noanswer', question_count=0, answer_count=0, "
                         "parse_msg=?, quality=? WHERE id=?",
                         ('无答案卷（卷面抽出 %d 题，0 题带答案）：按规则只登记不写题；补到答案后重解析即可' % len(qs),
                          quality, rid))
        print('[gate] 卷%d 无答案，只登记不写题（卷面 %d 题）' % (rid, len(qs)))
        return 'noanswer'
    with db.db() as conn:
        n_exist = conn.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
        _prev = conn.execute('SELECT question_count, answer_count FROM resources WHERE id=?',
                             (rid,)).fetchone()
        if not n_exist and not force:
            dups = dedupe.check_questions(conn, qs, exclude_rid=rid)
            if dups:
                _stage_pending(conn, rid, qs, status, msg, quality, difficulty, dups)
                print('[dup] 卷%d 有 %d/%d 题已在库，挂起待确认' % (rid, len(dups), len(qs)))
                return 'review'
        dedupe.unregister_rid(conn, rid)
        conn.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
        # 图片守卫（D250）：IMG 名里的 x²/x³ 改回 x2/x3；同卷同一张图只留最早那题的引用
        try:
            import img_guard as _ig
            _md = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'media', str(rid))
            _rn, _dp, _ch = _ig.sanitize(qs, _md)
            if _rn or _dp or _ch:
                print('[img] 卷%d 文件名规范 %d 处 / 重复引用 %d 处 / 补 IMG 断头 %d 处'
                      % (rid, _rn, _dp, _ch))
            _wm = _ig.strip_wm(qs, _md)
            if _wm:
                print('[img] 卷%d 剔除机构水印图 %d 题' % (rid, _wm))
            _pl = _ig.flag_piles(qs)
            if _pl:
                print('[img] 卷%d 公式碎片图堆 %d 题出池' % (rid, _pl))
        except Exception as _e:
            print('[img] 卷%d 守卫异常，放行：%s' % (rid, _e))
        # 卷内同文去重（§105 防线）：务必放在 img_guard 之后 —— 图引用已归并到最早那题，
        # 这里丢掉的重复题不会带走独占的图。
        try:
            _kept, _dn, _df = _same_rid_dedupe(qs)
            if _dn:
                print('[dupsame] 卷%d 同卷同文去重 %d 题（卷面 %d → %d），回填 %d 处'
                      % (rid, _dn, len(qs), len(_kept), _df))
                msg = '%s｜同卷去重 %d' % (msg, _dn)
                qs = _kept
        except Exception as _e:
            print('[dupsame] 卷%d 去重异常，放行：%s' % (rid, _e))
        # 答案错配守卫（D405）：答案段按题号跨板块兜底，会把判断题那块的 √/× 配到
        # 后面画图题/解答题上（卷43133 实测：8 分画图题答案是 √，原卷没有这个答案）。
        # 只清空「不可能属于该题」的答案并标待补，不删题、不改题干。
        try:
            if db.get_setting('ansguard_on', '1') != '0':
                import ans_guard as _ag
                _ag_n, _ag_det = _ag.apply(qs)
                if _ag_n:
                    n_ans = sum(1 for q in qs if q.get('has_answer', 1 if q['answer'] else 0))
                    msg = '%s｜答案疑错配 %d 处' % (msg, _ag_n)
                    print('[ansguard] 卷%d 清空错配答案 %d 处，例：%s' % (rid, _ag_n, _ag_det[:2]))
        except Exception as _e:
            print('[ansguard] 卷%d 异常，放行：%s' % (rid, _e))
        qids = []
        for q in qs:
            src = q.get('_num') if isinstance(q.get('_num'), int) else q['seq']
            cur = conn.execute(
                'INSERT INTO questions(resource_id,seq,src_seq,qtype,stem,options,answer,analysis,points,score,difficulty,images,has_answer)'
                ' VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (rid, q['seq'], src, q['qtype'], q['stem'], json.dumps(q['options'], ensure_ascii=False),
                 q['answer'], q['analysis'], json.dumps(q['points'], ensure_ascii=False),
                 q['score'], difficulty,
                 json.dumps(q['images'], ensure_ascii=False),
                 1 if q.get('has_answer', 1 if q['answer'] else 0) else 0))
            qids.append(cur.lastrowid)
        dedupe.register_many(conn, [(i, q['stem'], q.get('options'), q.get('qtype'))
                                    for i, q in zip(qids, qs)])
        # 解析后与原卷对照（D192）：重号/断号摘要并进 parse_msg，逐题对照表另存 CSV
        _warn = paper_check(qs)
        if _warn:
            msg = '%s｜对照：%s' % (msg, _warn)
        # 重解析降级告警（D202）：题数或答案数明显缩水时把前后对比写进 parse_msg。
        # 不自动回滚——解析器升级本来就会改变切题结果，回滚会挡住升级；只让老师一眼看见差值。
        try:
            _pq, _pa = (_prev[0] or 0, _prev[1] or 0) if _prev else (0, 0)
            if _pq and (len(qs) < _pq * 0.7 or (_pa >= 3 and n_ans < _pa * 0.7)):
                msg = '%s｜注意：重解析前 %d 题 %d 答案 → 现在 %d 题 %d 答案' % (
                    msg, _pq, _pa, len(qs), n_ans)
                print('[warn] 卷%d 重解析缩水：%d题/%d答案 -> %d题/%d答案'
                      % (rid, _pq, _pa, len(qs), n_ans))
        except Exception:
            pass
        # 先写卷级计数，再算 pickable：D178 的卷级答案门槛要读 resources.answer_count
        conn.execute('UPDATE resources SET parse_status=?, question_count=?, answer_count=?, parse_msg=?, quality=? WHERE id=?',
                     (status, len(qs), n_ans, msg, quality, rid))
        # 新入库的题按同一套规则算好 pickable，不然默认 1 会把讲义段放进组卷池
        conn.execute('UPDATE questions SET pickable = CASE WHEN (%s) THEN 1 ELSE 0 END '
                     'FROM resources AS r WHERE questions.resource_id=r.id AND questions.resource_id=?'
                     % pick_rules.cond('questions', 'r.subject'), (rid,))
        # 公式碎片图堆：题干几乎全是公式碎片图，网页上不可读 → 出池 + 留痕（与存量 _imgsmall_out.py 同口径）
        for _qid, _q in zip(qids, qs):
            _ns = _q.get('_pile')
            if not _ns:
                continue
            conn.execute('UPDATE questions SET pickable=0 WHERE id=?', (_qid,))
            conn.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                         "VALUES(?,?,?,?,?,?,'ingest',1) ON CONFLICT(qid,flag) DO UPDATE SET "
                         "sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,active=1",
                         (_qid, rid, 'formula_img_pile', 2,
                          'stem 内联公式碎片图 %d 张' % _ns, time.strftime('%Y-%m-%d %H:%M:%S')))
        # 入库前置质检：题干塌陷（�）、选项混进题干、题干过短、选项切分错乱的卷，
        # 解析完直接整卷进闸 + 清零 pickable，别等它进组卷池再出卷
        try:
            _ok, _why = _qc.apply(conn, rid, status)
            if not _ok:
                print('[qc] 卷%d 质检未过（%s），已进闸' % (rid, _why))
        except Exception as _e:
            print('[qc] 卷%d 质检异常，放行：%s' % (rid, _e))
        # 题级质量闸（D246 / C1 2026-12-12）：qc.py 只管卷级四类塌陷（整卷进闸），这里按判据
        # 逐题判，block 级只把命中的题移出组卷池、不牵连整卷，同时记进 quality_flags 台账
        # 供质检总览和后续批量处置。判据只认结构（题号、括号、空值、文件名），不认颜色/概率。
        #
        # 判据现在统一由 qa.py 管（结构 Q01–Q13 + 语义 R01–R16，跑哪些看 issue_registry），
        # 这里只调一次，两个开关各自管一半，避免同一卷被判两遍（R06 要解图，判两遍很贵）。
        # 开关：settings.qgate_on / settings.issue_gate_on，置 0 即关，不必改代码重发布。
        try:
            _fams = []
            if db.get_setting('qgate_on', '1') != '0':
                _fams.append('Q')
            if db.get_setting('issue_gate_on', '1') != '0':
                _fams.append('R')
            if _fams:
                import qa as _qa
                _b, _w, _fx = _qa.apply(conn, rid, source='gate', families=tuple(_fams), close=True)
                if _b:
                    print('[qgate] 卷%d block %d 题 / warn %d 题' % (rid, _b, _w))
                if _fx:
                    print('[issue] 卷%d %d 题 R07 选项从原卷补回，已放行' % (rid, _fx))
        except Exception as _e:
            print('[qgate] 卷%d 异常，放行：%s' % (rid, _e))
        # 统一质检闸门（§168 / D263 2026-12-14）：qc_rules.py 的 34 条判据在入库当场跑一遍。
        # 历史教训是一族问题用一个一次性脚本事后补，补完又被另一族判据报出来；
        # 这里把 34 条合并成入库闸：out/type 类直接处置，auto 类先修再入库，flag 类只留痕。
        # 开关：settings.qcrules_on，置 0 即关。
        _qcrules_changed = False
        try:
            if db.get_setting('qcrules_on', '1') != '0':
                import qc_rules as _qr
                _out_n = _fix_n = _type_n = _flag_n = 0
                for _i, _q in enumerate(qs):
                    _qid = qids[_i]
                    _hits = _qr.judge_all({"stem": _q.get('stem'), "options": _q.get('options'),
                                           "answer": _q.get('answer'), "analysis": _q.get('analysis'),
                                           "qtype": _q.get('qtype')}, {})
                    if not _hits:
                        continue
                    _sev1 = [h for h in _hits if h[3] == 1]
                    # 无 sev1 时不能只取第一条：一条题常同时命中 flag(T16 等) 与要处置的规则，
                    # 取首条会把 S04 改类型悄悄丢掉（自测 #999901 seq2 就是这么漏的）。
                    _targets = _sev1 or ([h for h in _hits if h[4] != 'flag'] or _hits[:1])
                    for _h in _targets:
                        _code, _name, _grp, _sev, _kind, _det, _src = _h
                        if _kind == 'out':
                            conn.execute("UPDATE questions SET pickable=0, txt_bad=1, txt_reason=? WHERE id=?",
                                         ('统一质检 %s：%s' % (_code, _name), _qid))
                            _out_n += 1
                        elif _kind == 'type':
                            # qc_rules 的 S09 仍按旧四题型判断，会把合法的 multi 误当非法值；
                            # 五种标准题型（pick_rules 已支持 multi）一律不在入库闸里改型。
                            if _code == 'S09' and (_q.get('qtype') or '') in (
                                    'choice', 'fill', 'judge', 'solve', 'multi'):
                                continue
                            _nt = 'choice' if _code == 'S04' else 'solve'
                            conn.execute("UPDATE questions SET qtype=? WHERE id=?", (_nt, _qid))
                            _q['qtype'] = _nt
                            _type_n += 1
                        elif _kind == 'auto':
                            _res = _qr.fix_field(_code, {"stem": _q.get('stem'), "options": _q.get('options'),
                                                         "answer": _q.get('answer'), "analysis": _q.get('analysis')}, {})
                            if _res:
                                _f, _v = _res
                                conn.execute("UPDATE questions SET %s=? WHERE id=?" % _f, (_v, _qid))
                                _q[_f] = _v
                                _fix_n += 1
                        else:
                            conn.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)"
                                         " VALUES(?,?,?,?,?,?,'ingest',1)"
                                         " ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,"
                                         " detail=excluded.detail, detected_at=excluded.detected_at, active=1",
                                         (_qid, rid, 'qc_' + _code.lower(), _sev, str(_det)[:80],
                                          time.strftime('%Y-%m-%d %H:%M:%S')))
                            _flag_n += 1
                if _out_n or _fix_n or _type_n or _flag_n:
                    print('[qcrules] 卷%d 出池 %d / 修 %d / 改类型 %d / 留痕 %d'
                          % (rid, _out_n, _fix_n, _type_n, _flag_n))
                # 统一质检的 S04 改题型 / auto 修字段会改变题目形态，复跑结构闸保证
                # P1 新规则（Q37–Q43：答案纯图/占位、填空多小问、解答题填空线、
                # 页码/试卷头、下一题/答案段头）按最终入库形态判定，不依赖调用顺序。
                _qcrules_changed = bool(_fix_n or _type_n)
        except Exception as _e:
            print('[qcrules] 卷%d 异常，放行：%s' % (rid, _e))
        try:
            if _qcrules_changed and db.get_setting('qgate_on', '1') != '0':
                import qa as _qa
                # 不复跑 close_gate：保留首轮判定留痕，只补判统一质检改题后的新命中
                _b2, _w2, _fx2 = _qa.apply(conn, rid, source='gate', families=('Q',), close=False)
                if _b2:
                    print('[qgate] 卷%d 统一质检改题后复判 block %d 题 / warn %d 题'
                          % (rid, _b2, _w2))
        except Exception as _e:
            print('[qgate] 卷%d 复判异常，放行：%s' % (rid, _e))
        # 原卷对照（D247）：parser 已给每道题算好 _cov（题干汉字在原卷题块里的覆盖率）。
        # 低于 0.6 的题＝抽出来的题面在原卷那一处找不到（串题/丢题/吞下一题/截断），
        # 按老师口径这种题不能进池，标 orig_unverified 留痕，等人工核或重解析。
        try:
            import origcheck as _oc
            _badi = [(i, q) for i, q in enumerate(qs)
                     if q.get('_cov') is not None and q['_cov'] < _oc.MINCOV]
            if _badi:
                import qa as _qa
                _qa.ensure_table(conn)
                tn = time.strftime('%Y-%m-%d %H:%M:%S')
                conn.executemany(
                    "INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source)"
                    " VALUES(?,?,?,?,?,?,?) ON CONFLICT(qid,flag) DO UPDATE SET"
                    " sev=excluded.sev, detail=excluded.detail, detected_at=excluded.detected_at,"
                    " source=excluded.source, active=1",
                    [(qids[i], rid, 'orig_unverified', 1,
                      '原卷对照覆盖率 %.2f（卷面题号 %s）' % (q['_cov'], q.get('_paper_no')), tn, 'orig')
                     for i, q in _badi])
                conn.executemany('UPDATE questions SET pickable=0 WHERE id=?', [(qids[i],) for i, _q in _badi])
                print('[orig] 卷%d %d 题与原卷对不上，已出池' % (rid, len(_badi)))
        except Exception as _e:
            print('[orig] 卷%d 对照落库异常，放行：%s' % (rid, _e))
        # 公式符号在位（根号族）：题干一个 √ 都没有、也没有图兜底，而原卷该题块
        # 里确实有矢量根号 → 只打 formula_lost 提示（不改 pickable）。
        # 按题号 y 带扫描的定位噪声大，自动出池会误伤，宁缺勿错所以只留痕。
        try:
            import formula_gate as _fg
            _bh = _fg.apply(conn, rid, qs, qids)
            if _bh:
                print('[fsym] 卷%d %d 题疑似根号丢失，已标记' % (rid, _bh))
        except Exception as _e:
            print('[fsym] 卷%d 跳过：%s' % (rid, _e))
        # 逐题对照表（D192）：卷详情页旁边留一份 CSV，老师可以拿原卷逐号核
        write_diff(rid, qs)
        # 题级难度（D194/D196）：入库当场打星。不做这一步，以后新解析的题
        # diff_star 为 NULL，组卷里一勾星级就 IN 匹配不上——静默消失，且不报错。
        try:
            diffscore.apply_rid(conn, rid)
        except Exception as _e:
            print('[diff] 卷%d 打星异常，已跳过（下次全量回填会补）：%s' % (rid, _e))
        # 卷级体检分级（P0-A）：入库当场刷新这一卷的分数/等级，供源头准入与质量看板用。
        # 独立表、不阻断入库；失败只打印，绝不影响写题。
        try:
            import tools.volume_health as _vh
            _g = _vh.refresh_rid(conn, rid)
            if _g:
                print('[volhealth] 卷%d 体检 %s 级' % (rid, _g))
        except Exception as _e:
            print('[volhealth] 卷%d 体检跳过：%s' % (rid, _e))


def _difficulty(name):
    if re.search(r'拔尖|培优|提升|压轴|竞赛|挑战|B卷', name):
        return '难'
    if re.search(r'基础|夯实|A卷|易错|入门', name):
        return '易'
    return '中'


def _stage_gate(r):
    """解析前的学段闸（D227）：库里 stage 可能是旧逻辑按目录判的

    文件归档一错（初中/高中卷放进 小学\\一年级\\化学\\），旧逻辑就按目录给出 stage=小学，
    整卷按小学规则解析、按小学年级入池。这里用 stage_guess 重判一遍：卷名里的
    「高一/初一/中考/知识点」压过目录，不一致就先把 resources 改对，再解析。
    学段一致时保留库里既有年级（人工认可的现状不许冲掉），只有年级空着才按判断结果补。
    """
    try:
        import stage_guess
        rid = r['id']
        parts = [p for p in re.split(r'[\\/]', r['path'] or '') if p]
        g = stage_guess.judge(r['name'] or '', parts)
        new_stage = g['stage']
        if not new_stage:
            return r
        cur_stage = r['stage'] or ''
        # 学段一致、年级已有 → 不动（人工认可的年级不许被冲掉）；年级空着且判得出就补
        if new_stage == cur_stage and ((r['grade'] or '') or not g['grade']):
            return r
        new_grade = r['grade'] or g['grade'] or ''
        if not stage_guess.consistent(new_stage, new_grade):
            new_grade = g['grade'] or ''
        db.execute('UPDATE resources SET stage=?, grade=? WHERE id=?', (new_stage, new_grade, rid))
        print('[stage] 卷%d 解析前修正 %s/%s -> %s/%s（%s）'
              % (rid, r['stage'] or '空', r['grade'] or '空', new_stage, new_grade or '空', g['why']))
        return db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    except Exception as e:
        print('[stage] 卷%s 学段闸跳过：%s' % (r.get('id'), e))
        return r


def parse_one(rid, force=False):
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        return {'ok': False, 'msg': '资料不存在'}
    if r.get('is_answer_key'):
        return {'ok': False, 'status': 'noanswer', 'count': r['question_count'],
                'msg': '这卷已标为答案卷（仅存答案、无题干），跳过解析不入池'}
    if r['parse_status'] == 'review' and not force:
        return {'ok': False, 'status': 'review', 'msg': '待确认入库，请先到「待确认入库」处理'}
    # 已处理过的卷不再重跑：noanswer 按 D192 本来就不写题，question_count=0 也算处理完
    if not force and r['parse_status'] in ('parsed', 'noanswer'):
        return {'ok': True, 'msg': '已解析', 'count': r['question_count']}
    if r['ext'] not in ('.doc', '.docx', '.pdf'):
        return {'ok': False, 'msg': '非试卷文档格式'}
    # 卷级准入分级（P0-A）：默认只记录不拦；settings.vol_gate=1 时 D 级卷不再自动解析，
    # 需人工确认后 force 重解析。这样源头分级有牙齿，又不改变既有入库行为。
    try:
        if str(db.get_setting('vol_gate', '0')) == '1' and not force:
            import tools.volume_health as _vh
            with db.db() as _c:
                _vh.ensure(_c)
                _row = _c.execute('SELECT grade,score FROM volume_health WHERE rid=?',
                                  (rid,)).fetchone()
            if _row and _row['grade'] == 'D':
                return {'ok': False, 'status': 'lowgrade',
                        'msg': '卷级体检 D 级（%d 分），被 vol_gate 拦下；人工确认后 force 重解析'
                               % _row['score']}
    except Exception as _e:
        print('[volhealth] 卷%s 准入跳过：%s' % (rid, _e))
    r = _stage_gate(r)          # 学段闸：先判小学/初中/高中，再解析（D227）
    try:
        t0 = time.time()
        status, qs, msg, quality = parser.parse_resource(r)
        # 记下这卷是用哪版引擎抽的（D400）：之后引擎一变，这卷就会被判 stale
        try:
            import engines
            db.execute('UPDATE resources SET parser_ver=? WHERE id=?',
                       (engines.fingerprint(), rid))
        except Exception as _e:
            print('[engines] 卷%s 版本戳写入跳过：%s' % (rid, _e))
        tag = save_questions(rid, qs, status, msg, quality, _difficulty(r['name']))
        if tag == 'review':
            return {'ok': False, 'status': 'review', 'count': len(qs),
                    'seconds': round(time.time() - t0, 1),
                    'msg': '有题目已在库中，已挂起待确认'}
        return {'ok': status in ('parsed', 'noanswer'), 'status': status, 'count': len(qs),
                'answer_count': sum(1 for q in qs if q.get('has_answer')), 'quality': quality,
                'seconds': round(time.time() - t0, 1), 'msg': msg}
    except Exception as e:
        db.execute('UPDATE resources SET parse_status=?, parse_msg=? WHERE id=?',
                   ('failed', str(e)[:300], rid))
        traceback.print_exc()
        return {'ok': False, 'msg': str(e)}


def confirm_pending(rid):
    """老师确认入库：把挂起的题真正写进去"""
    row = db.q1('SELECT * FROM ingest_pending WHERE rid=?', (rid,))
    if not row:
        return {'ok': False, 'msg': '没有待确认记录'}
    if row['status'] != 'wait':
        return {'ok': False, 'msg': '这条已处理过（%s）' % row['status']}
    qs = json.loads(row['payload'] or '[]')
    # force=True：已由老师拍板，跳过查重
    save_questions(rid, qs, row['parse_status'] or 'parsed', row['parse_msg'] or '',
                   row['quality'] or 0, row['difficulty'] or '中', force=True)
    db.execute("UPDATE ingest_pending SET status='confirmed', decided_at=? WHERE rid=?",
               (time.strftime('%Y-%m-%d %H:%M:%S'), rid))
    return {'ok': True, 'count': len(qs)}


def reject_pending(rid):
    """老师放弃入库：题不入库，卷标记为 rejected 不再自动重跑"""
    row = db.q1('SELECT * FROM ingest_pending WHERE rid=?', (rid,))
    if not row:
        return {'ok': False, 'msg': '没有待确认记录'}
    db.execute("UPDATE ingest_pending SET status='rejected', decided_at=? WHERE rid=?",
               (time.strftime('%Y-%m-%d %H:%M:%S'), rid))
    db.execute("UPDATE resources SET parse_status='rejected', parse_msg=?, question_count=0 WHERE id=?",
               ('老师放弃入库：%d 题中 %d 题与库中重复' % (row['nq'], row['n_dup']), rid))
    return {'ok': True}


MODES = {
    # 计算训练专项（独立目录，优先级最高）
    'calc': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_calc=1 AND parse_status IN ('pending','failed')
           ORDER BY CASE stage WHEN '小学' THEN 0 ELSE 1 END, name""",
    # 剩余全部（小学等）：初高中跑完后处理
    'rest': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status IN ('pending','failed')
             AND ext IN ('.docx','.doc','.pdf')
           ORDER BY CASE ext WHEN '.docx' THEN 0 WHEN '.doc' THEN 1 ELSE 2 END,
                    mtime DESC""",
    # 初高中优先（跳过小学）：docx 先行，含答案/解析优先
    'midhigh': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status IN ('pending','failed')
             AND stage IN ('初中','高中') AND ext IN ('.docx','.doc','.pdf')
           ORDER BY CASE ext WHEN '.docx' THEN 0 WHEN '.doc' THEN 1 ELSE 2 END,
                    CASE WHEN name LIKE '%答案%' OR name LIKE '%解析%' OR name LIKE '%教师版%' THEN 0 ELSE 1 END,
                    CASE stage WHEN '初中' THEN 0 ELSE 1 END,
                    mtime DESC""",
    # 初中数学解析版：命中率最高，按 八年级 → 九年级 → 七年级 顺序
    'math_mid': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status='pending' AND ext='.docx'
             AND stage='初中' AND subject='数学'
             AND (name LIKE '%解析版%' OR name LIKE '%教师版%' OR name LIKE '%含答案%')
           ORDER BY CASE grade WHEN '八年级' THEN 0 WHEN '九年级' THEN 1 WHEN '七年级' THEN 2 ELSE 3 END,
                    mtime DESC""",
    # 全学科解析版/教师版 docx（命中率高，按学段小学→初中→高中）
    'answer_docx': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status='pending' AND ext='.docx'
             AND (name LIKE '%解析版%' OR name LIKE '%教师版%' OR name LIKE '%含答案%')
           ORDER BY CASE stage WHEN '小学' THEN 0 WHEN '初中' THEN 1 WHEN '高中' THEN 2 ELSE 3 END,
                    mtime DESC""",
    # 剩余全部解析版/教师版 docx：初中优先、数学优先、八年级优先，再小学、高中
    'answer_all_docx': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status='pending' AND ext='.docx'
             AND stage IN ('小学','初中','高中')
             AND (name LIKE '%解析版%' OR name LIKE '%教师版%' OR name LIKE '%含答案%')
           ORDER BY CASE stage WHEN '初中' THEN 0 WHEN '小学' THEN 1 ELSE 2 END,
                    CASE subject WHEN '数学' THEN 0 WHEN '物理' THEN 1 WHEN '化学' THEN 2 ELSE 3 END,
                    CASE grade WHEN '八年级' THEN 0 WHEN '九年级' THEN 1 WHEN '七年级' THEN 2
                               WHEN '六年级' THEN 3 WHEN '五年级' THEN 4 ELSE 5 END,
                    mtime DESC""",
    # 剩余旧版 .doc 解析版/教师版（需要本机 Word 转换，较慢）
    'answer_all_doc': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status='pending' AND ext='.doc'
             AND stage IN ('小学','初中','高中')
             AND (name LIKE '%解析版%' OR name LIKE '%教师版%' OR name LIKE '%含答案%')
           ORDER BY CASE stage WHEN '初中' THEN 0 WHEN '小学' THEN 1 ELSE 2 END,
                    CASE subject WHEN '数学' THEN 0 WHEN '物理' THEN 1 WHEN '化学' THEN 2 ELSE 3 END,
                    CASE grade WHEN '八年级' THEN 0 WHEN '九年级' THEN 1 WHEN '七年级' THEN 2
                               WHEN '六年级' THEN 3 WHEN '五年级' THEN 4 ELSE 5 END,
                    mtime DESC""",
    # 剩余全部 .doc：带「解析/答案/教师」字样的先跑，再跑无答案的；学段 初中→小学→高中
    'all_doc': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status='pending' AND ext='.doc'
             AND stage IN ('小学','初中','高中')
           ORDER BY CASE WHEN name LIKE '%解析%' OR name LIKE '%答案%' OR name LIKE '%教师%' THEN 0 ELSE 1 END,
                    CASE stage WHEN '初中' THEN 0 WHEN '小学' THEN 1 ELSE 2 END,
                    CASE subject WHEN '数学' THEN 0 WHEN '物理' THEN 1 WHEN '化学' THEN 2 ELSE 3 END,
                    CASE grade WHEN '八年级' THEN 0 WHEN '九年级' THEN 1 WHEN '七年级' THEN 2
                               WHEN '六年级' THEN 3 ELSE 4 END,
                    mtime DESC""",
    # 数理化剩余 .doc：初中→高中→小学，数学→物理→化学
    'stem_doc': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status='pending' AND ext='.doc'
             AND subject IN ('数学','物理','化学')
           ORDER BY CASE stage WHEN '初中' THEN 0 WHEN '高中' THEN 1 ELSE 2 END,
                    CASE subject WHEN '数学' THEN 0 WHEN '物理' THEN 1 ELSE 2 END,
                    CASE grade WHEN '八年级' THEN 0 WHEN '九年级' THEN 1 WHEN '七年级' THEN 2
                               WHEN '高一' THEN 3 WHEN '高二' THEN 4 WHEN '高三' THEN 5 ELSE 6 END,
                    mtime DESC""",
    # 数理化 PDF：带「解析/答案/教师」字样的先跑（这些多是文字版，命中率高）
    'stem_pdf_ans': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status IN ('pending','failed') AND ext='.pdf'
             AND subject IN ('数学','物理','化学')
             AND (name LIKE '%解析%' OR name LIKE '%答案%' OR name LIKE '%教师%')
           ORDER BY CASE stage WHEN '初中' THEN 0 WHEN '高中' THEN 1 ELSE 2 END,
                    CASE subject WHEN '数学' THEN 0 WHEN '物理' THEN 1 ELSE 2 END,
                    mtime DESC""",
    # 剩下的数理化 PDF（多为扫描版，命中率低）
    'stem_pdf_rest': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status IN ('pending','failed') AND ext='.pdf'
             AND subject IN ('数学','物理','化学')
           ORDER BY CASE stage WHEN '初中' THEN 0 WHEN '高中' THEN 1 ELSE 2 END,
                    CASE subject WHEN '数学' THEN 0 WHEN '物理' THEN 1 ELSE 2 END,
                    mtime DESC""",
    # 计算训练（小学各年级 + 初中 10 模块）
    'calc': """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_calc=1 AND parse_status IN ('pending','failed')
           ORDER BY CASE stage WHEN '小学' THEN 0 ELSE 1 END, grade, mtime DESC""",
}


def candidates(limit=200, mode='default'):
    """预热候选：docx 优先，含答案/解析优先，小学初中优先"""
    if mode in MODES:
        return db.qall(MODES[mode] + ' LIMIT ?', (limit,))
    rows = db.qall(
        """SELECT id, name, stage, grade, subject, category, ext FROM resources
           WHERE dup_of IS NULL AND is_exam=1 AND parse_status IN ('pending','failed')
             AND ext IN ('.docx','.doc','.pdf')
           ORDER BY CASE stage WHEN '小学' THEN 0 WHEN '初中' THEN 1 WHEN '高中' THEN 2 ELSE 3 END,
                    CASE WHEN name LIKE '%答案%' OR name LIKE '%解析%' OR name LIKE '%教师版%' THEN 0 ELSE 1 END,
                    CASE ext WHEN '.docx' THEN 0 WHEN '.pdf' THEN 1 ELSE 2 END,
                    mtime DESC
           LIMIT ?""", (limit,))
    return rows


def warmup(limit=120, mode='default'):
    WARM_STATE.update({'running': True, 'done': 0, 'errors': 0, 'target': limit, 'mode': mode,
                       'q_gain': 0, 'started': time.strftime('%H:%M:%S'), 'finished': ''})
    try:
        todo = candidates(limit, mode=mode)
        WARM_STATE['target'] = len(todo)
        for i, r in enumerate(todo, 1):
            WARM_STATE['current'] = r['name'][:60]
            res = parse_one(r['id'])
            if res.get('ok') and res.get('answer_count', 0) >= 3:
                WARM_STATE['done'] += 1
                WARM_STATE['q_gain'] += res.get('answer_count', 0)
            else:
                WARM_STATE['errors'] += 1
            db.set_setting('warmup_progress', '%d/%d' % (i, len(todo)))
            time.sleep(0.05)
        db.set_setting('warmup_at', time.strftime('%Y-%m-%d %H:%M'))
    finally:
        WARM_STATE['running'] = False
        WARM_STATE['current'] = ''
        WARM_STATE['finished'] = time.strftime('%H:%M:%S')


def start_warmup_bg(limit=150, mode='default'):
    if WARM_STATE['running']:
        return False
    t = threading.Thread(target=warmup, args=(limit, mode), daemon=True)
    t.start()
    return True


def stats():
    total = db.q1('SELECT COUNT(*) c FROM resources')['c']
    exam = db.q1('SELECT COUNT(*) c FROM resources WHERE is_exam=1 AND dup_of IS NULL')['c']
    parsed = db.q1("SELECT COUNT(*) c FROM resources WHERE parse_status='parsed'")['c']
    noans = db.q1("SELECT COUNT(*) c FROM resources WHERE parse_status='noanswer'")['c']
    qcount = db.q1('SELECT COUNT(*) c FROM questions')['c']
    ans = db.q1('SELECT COUNT(*) c FROM questions WHERE has_answer=1')['c']
    return {'resources': total, 'exam_docs': exam, 'parsed': parsed, 'noanswer': noans,
            'questions': qcount, 'with_answer': ans}


if __name__ == '__main__':
    db.init_db()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'stats'
    if cmd == 'catalog':
        print(catalog.build_catalog(progress_cb=lambda n: print('  scanned', n)))
    elif cmd == 'parse':
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 50
        mode = sys.argv[3] if len(sys.argv) > 3 else 'default'
        print(warmup(n, mode=mode))
    elif cmd == 'one':
        print(parse_one(int(sys.argv[2]), force=True))
    else:
        print(stats())
