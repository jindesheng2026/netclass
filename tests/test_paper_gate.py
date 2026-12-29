# -*- coding: utf-8 -*-
"""组卷闸门 / 解析入库新规则 / 草稿失效题 / 卡密批次去重 单测。

不碰 data\\app.db；全部在临时 SQLite 库跑。
跑法：python -m unittest discover -s tests -v
"""
import json
import os
import sqlite3
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import pick_rules  # noqa: E402
import pool_gate  # noqa: E402
import paper_consistency  # noqa: E402
import qa  # noqa: E402
import quality_gate as qg  # noqa: E402
import rebuild_pickable as RPS  # noqa: E402


def _temp_db(schema_extra=''):
    path = os.path.join(tempfile.mkdtemp(prefix='netclass-gate-'), 't.db')
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
        CREATE TABLE resources(
            id INTEGER PRIMARY KEY, subject TEXT, grade TEXT, stage TEXT, edition TEXT,
            book_term TEXT, dup_of INTEGER, internal_only INTEGER, quality INTEGER, category TEXT);
        CREATE TABLE questions(
            id INTEGER PRIMARY KEY, resource_id INTEGER, seq INTEGER, qtype TEXT,
            stem TEXT, options TEXT, answer TEXT, analysis TEXT, points TEXT,
            has_answer INTEGER DEFAULT 1, pickable INTEGER DEFAULT 1,
            opts_bad INTEGER DEFAULT 0, cond_bad INTEGER DEFAULT 0, txt_bad INTEGER DEFAULT 0,
            difficulty TEXT DEFAULT '中', diff_star INTEGER, is_final INTEGER DEFAULT 0, sub TEXT);
        CREATE TABLE manual_block(qid INTEGER PRIMARY KEY);
        CREATE TABLE pool_block(rid INTEGER, active INTEGER DEFAULT 1);
        CREATE TABLE quality_flags(qid INTEGER NOT NULL, rid INTEGER NOT NULL DEFAULT 1,
            flag TEXT NOT NULL, sev INTEGER NOT NULL, detail TEXT, detected_at TEXT,
            source TEXT, active INTEGER DEFAULT 1, PRIMARY KEY(qid, flag));
        CREATE TABLE question_quality(qid INTEGER PRIMARY KEY, score INTEGER);
        CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT);
        %s
    """ % schema_extra)
    conn.execute("INSERT INTO resources VALUES(1,'数学','七年级','初中','北师大版','上',NULL,0,100,'同步')")
    conn.execute("INSERT INTO settings VALUES('pool_stages','小学,初中')")
    conn.commit()
    return conn, path


def _add_q(conn, qid, qtype='choice', stem='下列各数中最小的是（　）',
           options='["A. 1","B. 2","C. 3","D. 4"]', answer='A', analysis='',
           has_answer=1, pickable=1, difficulty='中', rid=1, points='["有理数"]'):
    conn.execute(
        'INSERT INTO questions(id,resource_id,seq,qtype,stem,options,answer,analysis,points,'
        'has_answer,pickable,difficulty) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
        (qid, rid, qid, qtype, stem, options, answer, analysis, points,
         has_answer, pickable, difficulty))
    conn.commit()


class PickRulesSqlTest(unittest.TestCase):
    def setUp(self):
        self.conn, self.path = _temp_db()

    def tearDown(self):
        self.conn.close()
        os.remove(self.path)

    def _sql_ok(self, qid):
        cond = pick_rules.cond('q', 'r.subject')
        return self.conn.execute(
            'SELECT CASE WHEN (%s) THEN 1 ELSE 0 END FROM questions q JOIN resources r '
            'ON r.id=q.resource_id WHERE q.id=?' % cond, (qid,)).fetchone()[0]

    def test_修正_multi_和选项图误杀(self):
        _add_q(self.conn, 1, 'multi', stem='下列说法正确的有（）', answer='AB')
        _add_q(self.conn, 2, 'choice', stem='如图，正确的选项是（）',
               options='["A. 【IMG:a.png】","B. 普通选项","C. 丙","D. 丁"]', answer='A')
        _add_q(self.conn, 3, 'choice', stem='如图所示，正确的选项是（）', answer='A')
        self.assertEqual(self._sql_ok(1), 1, 'multi 应允许')
        self.assertEqual(self._sql_ok(2), 1, '图在 options 里不应被判无图')
        self.assertEqual(self._sql_ok(3), 0, '真正无图仍要拦截')

    def test_答案与题型结构规则(self):
        _add_q(self.conn, 4, 'choice', stem='选择题一', answer='AB')
        _add_q(self.conn, 5, 'fill', stem='填空题题干足够长', answer='见详解')
        _add_q(self.conn, 6, 'fill', stem='计算：\n（1）第一问\n（2）第二问', answer='3')
        _add_q(self.conn, 7, 'solve', stem='求下列各式的值：____', answer='3')
        _add_q(self.conn, 8, 'choice', stem='正常单选题的题干足够长', answer='A')
        for qid, expect in ((4, 0), (5, 0), (6, 0), (7, 0), (8, 1)):
            self.assertEqual(self._sql_ok(qid), expect, 'qid=%s' % qid)

    def test_draw_where_实时拦截人工与活跃旗标(self):
        _add_q(self.conn, 10, stem='正常题一题干足够长', answer='A')
        _add_q(self.conn, 11, stem='人工出池题干足够长', answer='A')
        _add_q(self.conn, 12, stem='活跃旗标题干足够长', answer='A')
        _add_q(self.conn, 13, stem='卷级闸题干足够长', answer='A')
        _add_q(self.conn, 14, stem='仅se0提示题干足够长', answer='A')
        self.conn.execute("INSERT INTO manual_block VALUES(11)")
        self.conn.execute("INSERT INTO quality_flags(qid,flag,sev,active) VALUES(12,'img_squeeze',2,1)")
        self.conn.execute("INSERT INTO pool_block VALUES(1,1)")
        self.conn.execute("INSERT INTO quality_flags(qid,flag,sev,active) VALUES(14,'ha_restore',0,1)")
        self.conn.commit()
        where = pool_gate.draw_where('q', 'r', subject_expr='r.subject')
        ids = [r[0] for r in self.conn.execute(
            'SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
            + ' AND '.join(where) + ' ORDER BY q.id')]
        # 13/14 共用资源1的 pool_block，因此本轮全部因资源级闸被排除；单独验证旗标/人工块
        self.assertEqual(ids, [])
        self.conn.execute("UPDATE pool_block SET active=0")
        self.conn.commit()
        ids = [r[0] for r in self.conn.execute(
            'SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
            + ' AND '.join(where) + ' ORDER BY q.id')]
        self.assertIn(10, ids)
        self.assertIn(14, ids)       # sev=0 提示旗标不拦
        self.assertNotIn(11, ids)    # manual_block
        self.assertNotIn(12, ids)    # active sev2
        self.assertIn(13, ids)       # pool_block 已解除


class PoolGateContentTest(unittest.TestCase):
    def _q(self, **kw):
        d = dict(qtype='choice', stem='下列各数中最小的是（　）',
                 options='["A. 1","B. 2","C. 3","D. 4"]', answer='A',
                 has_answer=1, pickable=1)
        d.update(kw)
        return d

    def test_干净题通过(self):
        self.assertTrue(pool_gate.content_ok(self._q()))
        self.assertTrue(pool_gate.content_ok(self._q(qtype='multi', answer='ABD')))
        # 正文提到课本页码不算页脚
        self.assertTrue(pool_gate.content_ok(self._q(
            stem='阅读材料：北师大版教材九年级上册第39页介绍了赵爽弦图，请回答问题。')))

    def test_答案纯图与占位(self):
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', answer='【IMG:p1.png】')))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', answer='【IMG:p1.png】 ．')))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', answer='见详解')))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', answer='详见解析')))
        # 有文字+图不算纯图
        self.assertTrue(pool_gate.content_ok(self._q(
            qtype='solve', stem='解方程：x+1=2，写出解答过程。', options='[]',
            answer='x=1 【IMG:p1.png】')))

    def test_页码页脚混入(self):
        self.assertFalse(pool_gate.content_ok(self._q(
            stem='若关于 x 的不等式组无解，则满 0 − − 第 ≤ 25 页 不等式与不等式组·4 足条件的是（）')))
        self.assertFalse(pool_gate.content_ok(self._q(
            stem='下列各题中，结果是 15 的选项是（）',
            options='["A. 30","B. 24","C. 18","D. 15 页"]')))
        self.assertFalse(pool_gate.content_ok(self._q(stem='第 3 页，共 24 页')))

    def test_题型结构误判(self):
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', stem='计算：\n（1）第一问\n（2）第二问', answer='3')))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='solve', options='[]', stem='已知 x＝2，则 x² 的值为 ______．', answer='4')))
        # 含 (1) 的分式不是多小问
        self.assertTrue(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', stem='分式方程 (x+m)/(x−2)+(1)/(2−x)=3 有增根，则 m=____',
            answer='-1')))

    def test_选择题异常答案(self):
        self.assertFalse(pool_gate.content_ok(self._q(qtype='choice', answer='AB')))
        self.assertFalse(pool_gate.content_ok(self._q(qtype='choice', answer='A.')))
        self.assertFalse(pool_gate.content_ok(self._q(qtype='choice', answer='答案A')))
        self.assertFalse(pool_gate.content_ok(self._q(qtype='multi', answer='AA')))
        self.assertFalse(pool_gate.content_ok(self._q(qtype='judge', options='[]', answer='可能')))
        self.assertTrue(pool_gate.content_ok(self._q(qtype='multi', answer='AB、D')))

    def test_下一题与分卷标记(self):
        self.assertFalse(pool_gate.content_ok(self._q(
            stem='计算下列各式的值。\n5．求 x 的值')))
        self.assertFalse(pool_gate.content_ok(self._q(
            stem='已知 x＝2，求 x²。\n第Ⅱ卷 二、填空题')))
        self.assertFalse(pool_gate.content_ok(self._q(
            stem='第3页共24页')))

    def test_与解析入库qa规则口径对齐(self):
        # 填空答案含 (1)(2)
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', stem='计算下面各题，把结果填在横线上：',
            answer='（1）5；（2）9')))
        # 解答题空括号填空（全角/半角）
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='solve', options='[]', stem='解方程并填空：x+1=（　）', answer='3')))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='solve', options='[]', stem='解方程并填空：x+1=( )', answer='3')))
        # 试卷头 / 答案段头
        self.assertFalse(pool_gate.content_ok(self._q(
            stem='绝密★启用前 2024年数学试卷 下列各数中最小的是（　）')))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='solve', options='[]', stem='求下列各式的值。\n答案：A', answer='3')))
        # 占位答案带句号也认
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='fill', options='[]', answer='略。')))
        # 语英材料合并的“下一题”不拦（与 qa Q43 一致），但分卷标题仍拦
        self.assertTrue(pool_gate.content_ok(self._q(
            qtype='solve', options='[]', stem='阅读下面材料，回答问题。\n5．请根据材料回答问题',
            answer='3'), subject='语文'))
        self.assertFalse(pool_gate.content_ok(self._q(
            qtype='solve', options='[]', stem='阅读下面材料，回答问题。\n第Ⅱ卷',
            answer='3'), subject='语文'))

    def test_question_ok_检查库状态(self):
        self.assertFalse(pool_gate.question_ok(self._q(pickable=0)))
        self.assertFalse(pool_gate.question_ok(self._q(has_answer=0)))
        self.assertFalse(pool_gate.question_ok(self._q(answer='')))
        self.assertFalse(pool_gate.question_ok(self._q(manual_block=1)))
        self.assertFalse(pool_gate.question_ok(self._q(pool_block=1)))
        self.assertFalse(pool_gate.question_ok(self._q(_flagged=1)))
        self.assertTrue(pool_gate.question_ok(self._q()))


class QaParseGateTest(unittest.TestCase):
    def setUp(self):
        self.conn, self.path = _temp_db()
        self.conn.execute('CREATE TABLE IF NOT EXISTS question_fp(qid INTEGER PRIMARY KEY, fp TEXT)')
        self.conn.execute("UPDATE resources SET subject='数学', grade='七年级'")
        qa.seed(self.conn)

    def tearDown(self):
        self.conn.close()
        os.remove(self.path)

    def _find(self, qid):
        self.conn.execute('DELETE FROM quality_flags WHERE qid=?', (qid,))
        fs = qa.audit(self.conn, 1)
        return {(f['flag'], f['sev']) for f in fs if f['qid'] == qid}

    def test_新规则逐项命中(self):
        _add_q(self.conn, 1, qtype='choice', stem='下列各数中最小的是（　）', answer='A')
        self.assertEqual(self._find(1), set())
        _add_q(self.conn, 2, qtype='fill', stem='填空题题干足够长', options='[]', answer='【IMG:p1.png】')
        self.assertIn(('ans_img_only', 1), self._find(2))
        _add_q(self.conn, 3, qtype='fill', stem='填空题题干足够长', options='[]', answer='见详解')
        self.assertIn(('ans_placeholder', 1), self._find(3))
        _add_q(self.conn, 4, qtype='choice', stem='选择题题干足够长', answer='AB')
        self.assertIn(('choice_ans_bad', 1), self._find(4))
        _add_q(self.conn, 5, qtype='fill', stem='计算：\n（1）第一问\n（2）第二问',
               options='[]', answer='3')
        self.assertIn(('fill_subparts', 1), self._find(5))
        _add_q(self.conn, 6, qtype='solve', stem='求下列各式的值：______', options='[]', answer='3')
        self.assertIn(('solve_blank', 1), self._find(6))
        _add_q(self.conn, 7, qtype='choice', stem='题干 第 ≤ 25 页 不等式与不等式组·4 条件',
               answer='A')
        self.assertIn(('page_leak', 1), self._find(7))
        _add_q(self.conn, 8, qtype='solve', stem='求下列各题的值，写出过程。\n第Ⅱ卷 二、填空题',
               options='[]', answer='3')
        self.assertIn(('split_or_next_q', 1), self._find(8))
        _add_q(self.conn, 9, qtype='solve', stem='求下列各题的值，写出过程。\n5．求 x 的值',
               options='[]', answer='3')
        self.assertIn(('split_or_next_q', 1), self._find(9))

    def test_入库闸门当场出池(self):
        _add_q(self.conn, 2, qtype='fill', stem='填空题题干足够长', options='[]', answer='【IMG:p1.png】')
        _add_q(self.conn, 10, qtype='choice', stem='干净题题干足够长', answer='A')
        block, warn = qg.apply(self.conn, 1, source='test')
        self.assertGreaterEqual(block, 1)
        pick = dict(self.conn.execute('SELECT id,pickable FROM questions').fetchall())
        self.assertEqual(pick[2], 0)
        self.assertEqual(pick[10], 1)


class PaperConsistencyTest(unittest.TestCase):
    def test_缺失与不合闸题剔除并保持原下标分值(self):
        qmap = {1: {'id': 1}, 2: {'id': 2}, 3: {'id': 3}}
        ids = [1, 2, 3, 99]
        kept, dropped = paper_consistency.split_valid_ids(
            ids, qmap, lambda q: (q['id'] != 2, '已出池'))
        self.assertEqual(kept, [(0, 1), (2, 3)])
        self.assertEqual([d['qid'] for d in dropped], [2, 99])
        self.assertEqual(dropped[0]['reason'], '已出池')
        self.assertIn('不存在', dropped[1]['reason'])
        items, dropped2 = paper_consistency.build_draft_items(
            ids, qmap, lambda q: (q['id'] != 2, '已出池'), scores=[10, 20, 30, 40],
            mode='paper', kind_scores={'choice': 3}, kind_fn=lambda q: 'choice')
        self.assertEqual([q['id'] for q in items], [1, 3])
        self.assertEqual([q['seq'] for q in items], [1, 2])
        self.assertEqual([q['plan_score'] for q in items], [10.0, 30.0])
        self.assertEqual(paper_consistency.clean_scores([0, 2], [10, 20, 30, 40]), [10, 30])


class BackfillScriptTest(unittest.TestCase):
    def test_只收窄且不回池(self):
        conn, path = _temp_db()
        try:
            _add_q(conn, 1, stem='正常题一题干足够长', answer='A')
            _add_q(conn, 2, qtype='fill', stem='占位题题干足够长', options='[]', answer='见详解')
            _add_q(conn, 3, stem='人工出池题干足够长', answer='A')
            _add_q(conn, 4, stem='历史压零但现合规题干足够长', answer='A', pickable=0)
            conn.execute('INSERT INTO manual_block VALUES(3)')
            conn.commit()
            to_zero, to_one, samples, total = RPS.scan(conn)
            zids = {x[0] for x in to_zero}
            self.assertEqual(total, 4)
            self.assertIn(2, zids)
            self.assertIn(3, zids)
            self.assertNotIn(1, zids)
            self.assertEqual({x[0] for x in to_one}, {4})
            n0, n1, _ = RPS.apply_plan(conn, to_zero, to_one, allow_reenable=False)
            pick = dict(conn.execute('SELECT id,pickable FROM questions').fetchall())
            self.assertEqual(n0, 2)
            self.assertEqual(n1, 0)
            self.assertEqual((pick[1], pick[2], pick[3], pick[4]), (1, 0, 0, 0))
            n0, n1, _ = RPS.apply_plan(conn, [], to_one, allow_reenable=True)
            self.assertEqual(conn.execute('SELECT pickable FROM questions WHERE id=4').fetchone()[0], 1)
        finally:
            conn.close()
            os.remove(path)


class RedeemBatchTest(unittest.TestCase):
    """用临时 SQLite + 假 Flask（若环境没装 flask）直接测 redeem._build / _fetch。"""

    @classmethod
    def setUpClass(cls):
        if 'flask' not in sys.modules:
            try:
                import flask  # noqa: F401
            except Exception:
                m = types.ModuleType('flask')
                class _BP:
                    def __init__(self, *a, **k): pass
                    def route(self, *a, **k):
                        return lambda fn: fn
                m.Blueprint = _BP
                m.render_template = lambda *a, **k: ''
                m.request = types.SimpleNamespace(args={}, form={}, method='GET')
                m.redirect = lambda *a, **k: ''
                m.url_for = lambda *a, **k: ''
                m.session = {}
                m.flash = lambda *a, **k: None
                m.abort = lambda *a, **k: None
                m.send_file = lambda *a, **k: None
                m.Response = object
                m.jsonify = lambda *a, **k: ''
                sys.modules['flask'] = m
        import redeem as R
        cls.R = R

    def _make_db(self):
        conn, path = _temp_db()
        # 6 个单元，每个单元 120 题（总 720），覆盖 4 种题型
        unit_kws = {
            1: '立体图形', 2: '有理数', 3: '整式', 4: '角平分线', 5: '一元一次方程', 6: '统计图',
        }
        kinds = (['choice'] * 45 + ['fill'] * 30 + ['calc'] * 10 + ['solve'] * 35)
        qid = 1
        for u, kw in unit_kws.items():
            for j in range(120):
                k = kinds[j]
                if k == 'choice':
                    stem = '关于%s的选择题第%d题，下列选项正确的是（　）' % (kw, j)
                    opts, ans = '["A. 1","B. 2","C. 3","D. 4"]', 'A'
                elif k == 'fill':
                    stem = '关于%s的填空题第%d题，请填写答案 ______．' % (kw, j)
                    opts, ans = '[]', '3'
                elif k == 'calc':
                    stem = '计算关于%s的式子第%d题：1+2' % (kw, j)
                    opts, ans = '[]', '3'
                else:
                    stem = '关于%s的解答题第%d题，请写出证明过程。' % (kw, j)
                    opts, ans = '[]', '3'
                # difficulty 中/难 各半，满足期中期末 level
                diff = '中' if j % 2 == 0 else '难'
                qt = 'solve' if k == 'calc' else k
                _add_q(conn, qid, qtype=qt, stem=stem, options=opts, answer=ans,
                       difficulty=diff, points=json.dumps([kw], ensure_ascii=False))
                qid += 1
        # 混入应被闸门排除的题：都塞进第 1 单元关键词，确保若闸门失效会被抽到
        bad_start = qid
        bad_defs = [
            dict(stem='关于立体图形的占位答案题（　）', options='["A. 1","B. 2","C. 3","D. 4"]',
                 answer='见详解', qtype='choice'),
            dict(stem='关于立体图形的纯图答案题 ______', options='[]', answer='【IMG:p1.png】',
                 qtype='fill'),
            dict(stem='关于立体图形的多字母单选（　）', options='["A. 1","B. 2","C. 3","D. 4"]',
                 answer='AB', qtype='choice'),
            dict(stem='关于立体图形题干 第 ≤ 25 页 章节·4 的题（　）',
                 options='["A. 1","B. 2","C. 3","D. 4"]', answer='A', qtype='choice'),
            dict(stem='关于立体图形解答题题干带填空线 ______', options='[]', answer='3',
                 qtype='solve'),
        ]
        for bd in bad_defs:
            _add_q(conn, qid, qtype=bd['qtype'], stem=bd['stem'], options=bd['options'],
                   answer=bd['answer'])
            qid += 1
        # pickable=0 / manual_block / pool_block / active sev2
        _add_q(conn, qid, stem='关于立体图形已出池题（　）', answer='A', pickable=0); qid += 1
        _add_q(conn, qid, stem='关于立体图形人工出池题（　）', answer='A')
        conn.execute('INSERT INTO manual_block VALUES(?)', (qid,)); qid += 1
        # 给第 1 题挂 active sev2
        conn.execute("INSERT INTO quality_flags(qid,flag,sev,active) VALUES(1,'img_squeeze',2,1)")
        conn.commit()
        conn.close()
        return path, bad_start, qid

    def test_批次去重与闸门与分值(self):
        R = self.R
        path, bad_start, bad_end = self._make_db()
        raw = sqlite3.connect(path)
        raw.row_factory = sqlite3.Row
        class DB:
            def qall(self, sql, args=()): return [dict(r) for r in raw.execute(sql, args).fetchall()]
            def q1(self, sql, args=()):
                r = raw.execute(sql, args).fetchone()
                return dict(r) if r else None
            def get_setting(self, k, d=None):
                r = raw.execute('SELECT value FROM settings WHERE key=?', (k,)).fetchone()
                return r['value'] if r else d
        def qkind(q):
            t = (q['qtype'] or '').strip()
            if t in ('choice', 'multi'): return 'choice'
            if t in ('fill', 'judge'): return 'fill'
            s = q['stem'] or ''
            return 'calc' if any(w in s for w in ('计算', '化简', '解方程', '解不等式', '解下列', '求值')) else 'solve'
        old = dict(R.DEPS)
        R.DEPS.clear()
        R.DEPS.update({'db': DB(), 'qkind': qkind,
                       'PAPER_KINDS': [('choice', '选择题'), ('fill', '填空题'), ('calc', '计算题'), ('solve', '解答题')],
                       'KIND_SCORE': {'choice': 3.0, 'fill': 3.0, 'calc': 5.0, 'solve': 8.0}})
        R.clear_pool_cache()
        try:
            import random
            random.seed(1)
            papers, warn = R._build('七年级', '上册', '数学', True, True, True, '北师大版', '中')
            self.assertEqual(len(papers), 22)
            all_ids = [q['id'] for p in papers for q in p['qs']]
            self.assertEqual(len(all_ids), len(set(all_ids)), '同一批次 22 份卷不应重复抽到同一题')
            self.assertNotIn(1, all_ids, 'active sev2 题不应被抽')
            # 应被排除的 bad 题与出池/人工块不出现
            bad_ids = set(range(bad_start, bad_end)) | {bad_end - 1}
            self.assertFalse(bad_ids & set(all_ids), '应被闸门排除的题被抽到了')
            # 全量 25 题时仍为 100 分；任何短卷不得硬凑 100
            for p in papers:
                self.assertLessEqual(len(p['qs']), 25)
                self.assertEqual(p['score'], round(sum(q['score'] for q in p['qs']), 1))
                if len(p['qs']) == 25:
                    self.assertEqual(p['score'], 100.0)
            # 短卷不硬凑 100
            qs = [{'kind': 'choice'} for _ in range(3)]
            self.assertEqual(R._assign_score(qs), 9)
            # _fetch 校验失效题：缺题/出池剔除 + 连续 seq + 实算分值
            ids = [1, 2, 999999, 700]
            qs2, dropped = R._fetch(ids, report=True)
            self.assertLess(len(qs2), 4)
            self.assertTrue(any(d['qid'] == 999999 for d in dropped))
            self.assertEqual([q['seq'] for q in qs2], list(range(1, len(qs2) + 1)))
        finally:
            R.DEPS.clear(); R.DEPS.update(old)
            R.clear_pool_cache()
            raw.close()
            os.remove(path)


if __name__ == '__main__':
    unittest.main(verbosity=2)
