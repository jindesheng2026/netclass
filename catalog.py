# -*- coding: utf-8 -*-
"""资料库扫描：文件 -> 学段/年级/科目/类型 + 可考性"""
import os
import re
import hashlib
import time

from config import TEACH_ROOT, GRADE_STAGE, EXAM_CATEGORIES
import db
import stage_guess

GRADE_PAT = [
    ('一年级', r'一年级|一年[级級]|\b1年级|小学一年级'),
    ('二年级', r'二年级|二年[级級]|\b2年级'),
    ('三年级', r'三年级|三年[级級]|\b3年级'),
    ('四年级', r'四年级|四年[级級]|\b4年级'),
    ('五年级', r'五年级|五年[级級]|\b5年级'),
    ('六年级', r'六年级|六年[级級]|\b6年级|小升初'),
    ('七年级', r'七年级|七年[级級]|\b7年级|初一'),
    ('八年级', r'八年级|八年[级級]|\b8年级|初二'),
    ('九年级', r'九年级|九年[级級]|\b9年级|初三|中考'),
    ('高一', r'高一|高一[年级]?|必修[一二]'),
    ('高二', r'高二'),
    ('高三', r'高三|高考'),
]
SUBJECT_PAT = [(s, '道法' if s == '政治' else s) for s in ['语文', '数学', '英语', '物理', '化学', '生物', '政治', '历史', '地理', '科学', '道法', '信息技术']]
EXTRA_SUBJECT = [('道法', r'道德与法治|道法|品德'), ('科学', r'科学'), ('信息技术', r'信息技术')]

EDITION_PAT = r'(人教版|北师大版|苏教版|沪教版|湘教版|外研版|冀教版|鲁教版|部编版|浙教版|青岛版|北京版|华师大版|译林版|仁爱版|通用版)'
UNIT_PAT = [re.compile(r'第\s*([一二三四五六七八九十\d]+)\s*(?:单元|章|课)\s*[、:：]?\s*([^\s（(]{0,16})'),
            re.compile(r'(专题\s*[\d.]+)\s*([^\s（(]{0,16})')]

CAT_HINTS = [
    ('单元测试', r'单元|AB卷|测试卷|单元卷'),
    ('同步练', r'同步|课时|课后|随堂'),
    ('专项训练', r'专项|专题|压轴|举一反三|尖子生|计算训练|突破|题型|易错'),
    ('模拟卷', r'模拟|仿真|适应性'),
    ('统考真题', r'统考|期末|期中|学业水平|区考|校考|月考|开学考|中考[^/]{0,20}?(?:真题|试题|试卷|卷)|生地[^/]{0,8}(?:试卷|真题)'),
    ('讲义', r'讲义|学案|教案|知识|梳理|复习'),
    ('教辅整书', r'教辅|教材全解|一遍过|五三|必刷题|整书'),
    ('课件与音视频', r'课件|ppt|音频|视频'),
]
IGNORE_EXT = {'.db', '.ini', '.css', '.js', '.html', '.txt', '.lnk', '.url', '.torrent'}
DOC_EXT = {'.doc', '.docx', '.pdf'}
KEEP_EXT = DOC_EXT | {'.ppt', '.pptx', '.xls', '.xlsx', '.jpg', '.jpeg', '.png', '.gif', '.mp3', '.mp4', '.zip'}


def infer(path_parts, name):
    """从路径和文件名推断元数据

    学段由 stage_guess 判（2026-12-08 起）：显式年级词 > 中考/高考别名 > 归档目录 > 学科知识点。
    过去是目录压住卷名，文件归档一错就自相矛盾（小学\\一年级\\化学\\ 里放着「高一年级调研考试」）。
    年级仍按 GRADE_PAT 走，保持库里既有精度（小升初目录里的五年级卷不会被改成五年级或六年级）；
    只有年级与学段打架时，才以学段为准校正。
    """
    joined = '/'.join(path_parts) + '/' + name
    # 「期中考试」「期中考前」里的「中考」是"期中+考"，不是中考（#1408188 就是这么错的）
    j_nozk = re.sub(r'期中\s*考[试查测核卷题]?', '期中', joined)
    r = stage_guess.judge(name, path_parts)
    stage, grade = r['stage'], r['grade']
    if not grade:
        # 兜底：剥掉「初三年级」「高一年级」里的中文年级词，否则 GRADE_PAT 会把
        # 「初三年级」的「三年级」当成小学三年级（D219 那条「防子串误吞」的同一类）
        j_g = re.sub(r'[初高][一二三]年级?', '#', j_nozk)
        for g, pat in GRADE_PAT:
            if re.search(pat, j_g):
                grade = g
                break
    if not stage and grade:
        stage = GRADE_STAGE.get(grade, '')
    # 自洽修正：grade 说小学、stage 说初中 → 以 stage 为准（stage 是判器给的学段，更可信）
    if grade and stage and GRADE_STAGE.get(grade, '') and GRADE_STAGE[grade] != stage:
        grade = ''

    subject = ''
    for s in ['语文', '数学', '英语', '物理', '化学', '生物', '政治', '历史', '地理', '科学', '道法', '信息技术']:
        if any(p == s or p.startswith(s) for p in path_parts) or s in name:
            subject = '道法' if s == '政治' else s
            break
    if not subject:
        for s, pat in EXTRA_SUBJECT:
            if re.search(pat, joined):
                subject = s
                break

    category = ''
    for cat, pat in CAT_HINTS:
        if any(re.search(pat, p) for p in path_parts[2:]) or re.search(pat, name):
            category = cat
            break
    if not category:
        category = '其他'

    edition = ''
    m = re.search(EDITION_PAT, joined)
    if m:
        edition = m.group(1)

    unit = ''
    for p in reversed(path_parts[2:]):
        for pat in UNIT_PAT:
            mm = pat.search(p)
            if mm:
                unit = (mm.group(1) + ' ' + (mm.group(2) or '')).strip()
                break
        if unit:
            break
    if not unit:
        for pat in UNIT_PAT:
            mm = pat.search(name)
            if mm:
                unit = (mm.group(1) + ' ' + (mm.group(2) or '')).strip()
                break

    year = ''
    m = re.search(r'(20\d{2})', name) or re.search(r'(20\d{2})', '/'.join(path_parts[-3:]))
    if m:
        year = m.group(1)
    return stage, grade, subject, category, edition, unit, year


def is_exam_candidate(category, ext, name):
    if ext not in DOC_EXT:
        return 0
    if category in EXAM_CATEGORIES:
        return 1
    if re.search(r'试卷|测试|练习|真题|模拟|卷', name):
        return 1
    return 0


def dedupe_key(name, size):
    base = re.sub(r'[（(]\d+[）)]$', '', os.path.splitext(name)[0])
    base = re.sub(r'_\d+$', '', base).strip().lower()
    return (base, size)


def build_catalog(progress_cb=None):
    t0 = time.time()
    rows = []
    seen = {}
    total = 0
    for dirpath, dirnames, filenames in os.walk(TEACH_ROOT):
        dirnames[:] = [d for d in dirnames if d not in ('$RECYCLE.BIN', 'System Volume Information', '.git')]
        rel = os.path.relpath(dirpath, TEACH_ROOT)
        parts = [] if rel == '.' else rel.split(os.sep)
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in IGNORE_EXT or ext not in KEEP_EXT:
                continue
            fp = os.path.join(dirpath, fn)
            try:
                stt = os.stat(fp)
            except Exception:
                continue
            if stt.st_size == 0:
                continue
            stage, grade, subject, category, edition, unit, year = infer(parts, fn)
            key = (fn.lower(), stt.st_size)
            dup_of = seen.get(key)
            if dup_of is None:
                seen[key] = None
            rows.append((fp, fn, ext, stt.st_size, stt.st_mtime, stage, grade, subject,
                         category, edition, unit, year, is_exam_candidate(category, ext, fn)))
            total += 1
            if progress_cb and total % 5000 == 0:
                progress_cb(total)
    # 去重：同名同大小的第二份标记 dup
    sig = {}
    for r in rows:
        sig.setdefault(dedupe_key(r[1], r[3]), []).append(r[0])

    with db.db() as conn:
        conn.executemany(
            'INSERT INTO resources(path,name,ext,size,mtime,stage,grade,subject,category,edition,unit,year,is_exam)'
            ' VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)'
            ' ON CONFLICT(path) DO UPDATE SET name=excluded.name, ext=excluded.ext, size=excluded.size,'
            ' mtime=excluded.mtime, stage=excluded.stage,'
            # 学段变了才改年级；学段没变就保留库里既有年级（小升初目录里的五年级卷标六年级、
            # 学而思目录名与卷名不一致这类，是人工认可的现状，扫描不能把它们冲掉）
            ' grade=CASE WHEN resources.stage=excluded.stage AND COALESCE(resources.grade,\'\')<>\'\''
            '   THEN resources.grade ELSE excluded.grade END,'
            ' subject=excluded.subject,'
            ' category=excluded.category, edition=excluded.edition, unit=excluded.unit, year=excluded.year,'
            ' is_exam=excluded.is_exam',
            [r[:13] for r in rows])
        # 清理不存在的文件
        alive = set(r[0] for r in rows)
        dead = [row['id'] for row in conn.execute('SELECT id, path FROM resources').fetchall()
                if row['path'] not in alive]
        for rid in dead:
            conn.execute('DELETE FROM resources WHERE id=?', (rid,))
        # 标记重复文件（同目录层级同名同大小）
        for key, paths in sig.items():
            if len(paths) > 1:
                keep = sorted(paths, key=lambda p: (len(p), p))[0]
                keep_id = conn.execute('SELECT id FROM resources WHERE path=?', (keep,)).fetchone()
                kid = keep_id[0] if keep_id else None
                conn.execute('UPDATE resources SET dup_of=NULL WHERE path=?', (keep,))
                for p in paths:
                    if p != keep:
                        conn.execute('UPDATE resources SET dup_of=? WHERE path=?', (kid, p))
    stats = {'files': len(rows), 'seconds': round(time.time() - t0, 1),
             'exams': sum(1 for r in rows if r[12])}
    return stats
