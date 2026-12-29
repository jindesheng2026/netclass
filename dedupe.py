# -*- coding: utf-8 -*-
"""入库查重：题干指纹与重复判定

口径（2026-12-06 D165 定）：
  归一化 = 去掉图片标记【IMG:x】/【FIG:x】，再删掉所有空白（含全角空格、换行）
  选择题指纹 = md5(归一化题干 + "||" + 归一化选项)，选项不同就是不同题
      —— 只用题干会把「下列计算正确的是（）」这类泛题干全判成重复（全库 16,895 组）
  其它题型指纹 = md5(归一化题干)
  不参与查重：占位题干、非选择题题干不足 16 字、选择题不足 4 字或没有实质选项、
      题干含图但去图后不足 30 字、答题卡/试卷须知/涂卡格子/纯下划线模板

为什么先去图片标记：同一道题在不同卷里切出的图片文件名不同，不去标记会让同一题永远判不重复。
"""
import re
import json
import hashlib
from normalize import stem_key as norm

_RE_IMG = re.compile(r'【(?:IMG|FIG):[^】]*】')
_RE_WS = re.compile(r'[\s\u3000\xa0]+')
_RE_PLACE = re.compile(r'题干缺失|题干为空|仅存答案与解析')
_RE_JUNK = re.compile(r'保持卡面清洁|错误填涂|答题卡|注意事项|本卷共|考试结束后|考生须知|缺考标记'
                      r'|答题区域内作答|黑色矩形边框|答案无效|答题卷上按规定作答|答案一律无效'
                      r'|回答第\s*[IⅠ]\s*卷|答在答题|填写在答题|将答案填在'
                      r'|字迹清晰.{0,60}可得|worksheet|Handwritingpractice|letterformation|_{6,}')
_RE_BLANK_OPT = re.compile(r'^[\s\-—_．.、]*$')
MIN_LEN = 16          # 非选择题：太短的题干（「计算：」「解方程。」）判重必误伤
MIN_LEN_IMG = 30      # 题干靠图表达、去图后只剩这点字：内容在图片里，判不了重
MIN_LEN_CHOICE = 4
CHOICE_TYPES = ('choice', 'multi')


def _norm_opts(options):
    if not options:
        return ''
    if isinstance(options, str):
        try:
            options = json.loads(options)
        except Exception:
            return _RE_WS.sub('', options)
    if not isinstance(options, (list, tuple)):
        return ''
    items = []
    for x in options:
        t = _RE_WS.sub('', _RE_IMG.sub('', str(x or '')))
        if t and not _RE_BLANK_OPT.match(t):
            items.append(t)
    return '｜'.join(items)


def fp_of(stem, options=None, qtype=None, strict=True):
    """题干指纹；不值得查重的返回 None"""
    raw = stem or ''
    s = norm(raw)
    if strict and (_RE_PLACE.search(s) or _RE_JUNK.search(s)
                   or (s.count('[A]') >= 2 and s.count('[B]') >= 2)):
        return None
    if qtype in CHOICE_TYPES:
        o = _norm_opts(options)
        if len(s) < MIN_LEN_CHOICE or len(o) < 4 or '｜' not in o:
            return None
        return hashlib.md5((s + '||' + o).encode('utf-8')).hexdigest()[:16]
    if len(s) < MIN_LEN:
        return None
    # 题干里挂了图片、文字部分又很短：题目内容大概率在图里，去图后无法判断是否同题
    if _RE_IMG.search(raw) and len(s) < MIN_LEN_IMG:
        return None
    return hashlib.md5(s.encode('utf-8')).hexdigest()[:16]


def _qkey(q):
    return fp_of(q.get('stem'), q.get('options'), q.get('qtype'))


def lookup(conn, fps, exclude_rid=None):
    """查库中已有的相同题。

    返回 {fp: {'qid','rid','stem'}}，每 fp 取第一个命中
    """
    fps = [f for f in dict.fromkeys(fps) if f]
    if not fps:
        return {}
    out = {}
    CH = 400
    for i in range(0, len(fps), CH):
        chunk = fps[i:i + CH]
        qm = ','.join('?' * len(chunk))
        sql = ("SELECT f.fp, f.qid, q.resource_id rid, q.stem FROM question_fp f "
               "JOIN questions q ON q.id=f.qid WHERE f.fp IN (%s)" % qm)
        args = list(chunk)
        if exclude_rid:
            sql += " AND q.resource_id<>?"
            args.append(exclude_rid)
        for r in conn.execute(sql, args):
            out.setdefault(r['fp'], {'qid': r['qid'], 'rid': r['rid'], 'stem': r['stem']})
    return out


def check_questions(conn, qs, exclude_rid=None, strict=True):
    """对一批题做查重，返回重复明细列表"""
    keys = [fp_of(q.get('stem'), q.get('options'), q.get('qtype'), strict) for q in qs]
    hit = lookup(conn, keys, exclude_rid=exclude_rid)
    dups = []
    for q, fp in zip(qs, keys):
        h = hit.get(fp) if fp else None
        if h:
            dups.append({
                'seq': q.get('seq'),
                'fp': fp,
                'dup_qid': h['qid'],
                'dup_rid': h['rid'],
                'dup_stem': (h['stem'] or '')[:120],
            })
    return dups


def register_many(conn, rows):
    """rows: [(qid, stem, options, qtype)] 或 [(qid, stem)]"""
    buf = []
    for row in rows:
        qid, stem = row[0], row[1]
        opts = row[2] if len(row) > 2 else None
        qt = row[3] if len(row) > 3 else None
        fp = fp_of(stem, opts, qt)
        if fp:
            buf.append((fp, qid))
    if buf:
        conn.executemany('INSERT OR IGNORE INTO question_fp(fp, qid) VALUES(?,?)', buf)
    return len(buf)


def unregister_rid(conn, rid):
    """删掉某卷的题后，同步清掉这些题的指纹"""
    conn.execute('DELETE FROM question_fp WHERE qid IN (SELECT id FROM questions WHERE resource_id=?)', (rid,))
