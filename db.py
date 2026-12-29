# -*- coding: utf-8 -*-
"""SQLite 数据层"""
import os
import sqlite3
from contextlib import contextmanager

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'student',      -- student / teacher
    grade TEXT,
    subjects TEXT,                              -- 逗号分隔
    created_at TEXT NOT NULL,
    last_login TEXT,
    approved INTEGER DEFAULT 0,                  -- 导出权限：0 待老师确认 / 1 已开通
    approved_at TEXT
);

CREATE TABLE IF NOT EXISTS resources(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    ext TEXT,
    size INTEGER,
    mtime REAL,
    stage TEXT,
    grade TEXT,
    subject TEXT,
    category TEXT,
    edition TEXT,
    unit TEXT,
    year TEXT,
    is_exam INTEGER DEFAULT 0,
    parse_status TEXT DEFAULT 'pending',        -- pending / parsed / noanswer / failed / scanned / notpaper(非试卷)
    question_count INTEGER DEFAULT 0,
    answer_count INTEGER DEFAULT 0,
    text_len INTEGER DEFAULT 0,
    parse_msg TEXT,
    dup_of INTEGER,
    quality INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_res_filter ON resources(stage, grade, subject, category);
CREATE INDEX IF NOT EXISTS idx_res_parse ON resources(parse_status, is_exam);

CREATE TABLE IF NOT EXISTS questions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    src_seq INTEGER,                            -- 原卷题号（seq 是解析后重编的 1..N）
    qtype TEXT NOT NULL,                        -- choice / multi / judge / fill / solve
    stem TEXT,
    options TEXT,                               -- JSON 列表
    answer TEXT,
    analysis TEXT,
    points TEXT,                                -- JSON 知识点标签
    score REAL DEFAULT 2,
    difficulty TEXT DEFAULT '中',
    images TEXT,                                -- JSON 图片地址列表
    has_answer INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_q_res ON questions(resource_id, seq);
CREATE INDEX IF NOT EXISTS idx_q_type ON questions(qtype);

CREATE TABLE IF NOT EXISTS exams(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    kind TEXT NOT NULL,                         -- paper / drill / retry
    resource_id INTEGER,
    title TEXT,
    stage TEXT, grade TEXT, subject TEXT,
    topics TEXT,
    question_ids TEXT NOT NULL,                 -- JSON
    total_score REAL DEFAULT 0,
    duration INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    submitted_at TEXT,
    score REAL,
    auto_score REAL,
    pending_score REAL,
    status TEXT DEFAULT 'ongoing',              -- ongoing / done
    up_over INTEGER DEFAULT 0                   -- 是否已人工复核完成
);
CREATE INDEX IF NOT EXISTS idx_exam_user ON exams(user_id, created_at);

CREATE TABLE IF NOT EXISTS answers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER NOT NULL,
    question_id INTEGER NOT NULL,
    seq INTEGER,
    user_answer TEXT,
    verdict TEXT,                               -- right / wrong / partial / pending / blank
    score REAL DEFAULT 0,
    auto_score REAL DEFAULT 0,
    final_score REAL,
    keyword_hit TEXT,
    teacher_score REAL,
    UNIQUE(exam_id, question_id)
);
CREATE INDEX IF NOT EXISTS idx_ans_exam ON answers(exam_id);

CREATE TABLE IF NOT EXISTS settings(
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE IF NOT EXISTS parse_jobs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER,
    status TEXT,
    msg TEXT,
    at TEXT
);

CREATE TABLE IF NOT EXISTS plans(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    stage TEXT,                                 -- 小学 / 初中 / 高中
    grade TEXT,
    subject TEXT,
    total_lessons REAL DEFAULT 0,
    price REAL DEFAULT 0,                       -- 每次课时费
    start_date TEXT,
    status TEXT DEFAULT 'active',               -- active / closed
    attend TEXT DEFAULT '参加',                  -- 参加 / 已完成 / 未参加
    note TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_plan_student ON plans(student_id, status);

CREATE TABLE IF NOT EXISTS plan_records(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    kind TEXT NOT NULL,                         -- lesson 上课 / payment 收款 / refund 退费 / adjust 调整
    date TEXT NOT NULL,
    hours REAL DEFAULT 0,                       -- 上课课时
    amount REAL DEFAULT 0,                      -- 上课应收 / 收退金额
    note TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rec_plan ON plan_records(plan_id, date);

CREATE TABLE IF NOT EXISTS schedules(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    weekday INTEGER NOT NULL,                   -- 1=周一 … 7=周日
    start_time TEXT NOT NULL,                   -- '16:30'
    hours REAL DEFAULT 2,                       -- 每次课时
    start_week TEXT,                            -- 生效起始周的周一日期
    active INTEGER DEFAULT 1,
    note TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sch_plan ON schedules(plan_id, weekday);

CREATE TABLE IF NOT EXISTS homework(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    plan_id INTEGER,
    title TEXT NOT NULL,
    grade TEXT, subject TEXT, topic TEXT DEFAULT '',
    qcount INTEGER DEFAULT 10,
    difficulty TEXT DEFAULT '',
    due_date TEXT,
    note TEXT,
    status TEXT DEFAULT 'todo',                  -- todo / doing / done
    exam_id INTEGER,
    score REAL,
    created_at TEXT NOT NULL,
    done_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_hw_student ON homework(student_id, status);

-- 题干指纹：入库查重用。fp = 去空白、去图片标记后的题干 md5 前 16 位
-- 为什么要单独表：questions 115 万行，直接在 stem 上做归一化比对无法走索引
CREATE TABLE IF NOT EXISTS question_fp(
    fp TEXT NOT NULL,
    qid INTEGER NOT NULL,
    PRIMARY KEY(fp, qid)
);
CREATE INDEX IF NOT EXISTS idx_qfp ON question_fp(fp);

-- 入库待确认：新卷首次解析结果若与库中题目重复，先存这里等老师决定
CREATE TABLE IF NOT EXISTS ingest_pending(
    rid INTEGER PRIMARY KEY,
    name TEXT,
    subject TEXT, stage TEXT, grade TEXT, category TEXT,
    nq INTEGER DEFAULT 0,
    n_dup INTEGER DEFAULT 0,
    dup_detail TEXT,                            -- JSON：[{seq,fp,dup_qid,dup_rid,dup_stem}]
    payload TEXT,                               -- JSON：解析出的全部题目
    parse_status TEXT,                          -- 原解析状态 parsed/noanswer
    parse_msg TEXT,
    quality INTEGER DEFAULT 0,
    difficulty TEXT,
    status TEXT DEFAULT 'wait',                 -- wait / confirmed / rejected
    created_at TEXT,
    decided_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_ip_status ON ingest_pending(status, created_at);
"""


def connect(path=None):
    """打开连接。path 为空时连正式库；测试传临时库路径即可绕开生产数据。"""
    conn = sqlite3.connect(path or DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA journal_mode=WAL')
    conn.execute('PRAGMA synchronous=NORMAL')
    return conn


@contextmanager
def db(path=None):
    conn = connect(path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with db() as conn:
        conn.executescript(SCHEMA)
        conn.execute('''CREATE TABLE IF NOT EXISTS paper_drafts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT,
            grade TEXT, subject TEXT,
            config TEXT,                 -- JSON 题型配额 {"choice":10,"fill":6,"calc":2,"solve":7}
            question_ids TEXT NOT NULL,  -- JSON 有序题号
            created_at TEXT NOT NULL
        )''')
        # 我的卷型（D198）：老师常组的卷子存下来，下次一键复用，不用每次重设配额/配比
        conn.execute('''CREATE TABLE IF NOT EXISTS paper_templates(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT,
            grade TEXT, subject TEXT,
            config TEXT,                 -- JSON {"quota":{...},"layout":"exam","mix":"721","stars":[],"final_only":false}
            created_at TEXT NOT NULL
        )''')
        # 老库补字段：卷级解析引擎指纹（D400）
        # 记下这卷是用哪版引擎抽的；与当前引擎不同即 stale，可触发重解析。
        # 存量卷留 NULL，表示「从未记录过版本」，按 stale 处理。
        rcols = [r[1] for r in conn.execute('PRAGMA table_info(resources)').fetchall()]
        if 'parser_ver' not in rcols:
            conn.execute("ALTER TABLE resources ADD COLUMN parser_ver TEXT")
        # 老库补字段：培训计划的参加状态（默认「参加」）
        cols = [r[1] for r in conn.execute('PRAGMA table_info(plans)').fetchall()]
        if 'attend' not in cols:
            conn.execute("ALTER TABLE plans ADD COLUMN attend TEXT DEFAULT '参加'")
        # 老库补字段：账号导出权限（0 待老师确认 / 1 已开通）
        ucols = [r[1] for r in conn.execute('PRAGMA table_info(users)').fetchall()]
        if 'approved' not in ucols:
            conn.execute("ALTER TABLE users ADD COLUMN approved INTEGER DEFAULT 0")
            # 存量账号视为已开通，避免老学员突然不能导试卷
            conn.execute("UPDATE users SET approved=1")
        if 'approved_at' not in ucols:
            conn.execute("ALTER TABLE users ADD COLUMN approved_at TEXT")
        # 停用账号：1 表示停用（不能登录，已登录的当场踢出），数据全保留
        if 'disabled' not in ucols:
            conn.execute("ALTER TABLE users ADD COLUMN disabled INTEGER DEFAULT 0")
        if 'disabled_at' not in ucols:
            conn.execute("ALTER TABLE users ADD COLUMN disabled_at TEXT")
        # 考试卷面分值：按卷型模板逐题给分时记下 {题号: 分值}，判分/复核都按这份分值算
        ecols = [r[1] for r in conn.execute('PRAGMA table_info(exams)').fetchall()]
        if 'q_scores' not in ecols:
            conn.execute("ALTER TABLE exams ADD COLUMN q_scores TEXT")
        # 题型细分：物理的解答题拆成 作图/实验/计算/综合/科普，组卷按真题结构逐段抽
        qcols = [r[1] for r in conn.execute('PRAGMA table_info(questions)').fetchall()]
        if 'sub' not in qcols:
            conn.execute("ALTER TABLE questions ADD COLUMN sub TEXT")
        # 搜题页按细分过滤靠这个索引：百万题 LIKE 全扫 1.4 秒 → 命中子集 0.02 秒
        conn.execute("CREATE INDEX IF NOT EXISTS idx_questions_sub ON questions(sub)")
        # 原卷题号（D192）：seq 是解析后 1..N 重编，src_seq 记卷面上真实印的题号，
        # 中间丢一题也能和原卷逐号对照；重编号的无题号卷此列等于 seq
        if 'src_seq' not in qcols:
            conn.execute("ALTER TABLE questions ADD COLUMN src_seq INTEGER")
            conn.execute("UPDATE questions SET src_seq=seq WHERE src_seq IS NULL")
        # 题级难度（D194）：原来的 difficulty 是按文件名猜的卷级标签（84.5% 都是"中"），
        # 这里单独存算出来的 0-100 分、五星档和压轴标记，不动老字段
        if 'diff_score' not in qcols:
            conn.execute("ALTER TABLE questions ADD COLUMN diff_score REAL")
            conn.execute("ALTER TABLE questions ADD COLUMN diff_star INTEGER")
            conn.execute("ALTER TABLE questions ADD COLUMN is_final INTEGER DEFAULT 0")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_questions_star ON questions(diff_star)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_questions_final ON questions(is_final)")
        # 登录来源：每个账号每个 IP 只记一条，首次落库 seen=0，老师看板提示后可置 1
        conn.execute("""CREATE TABLE IF NOT EXISTS login_events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ip TEXT NOT NULL,
            ua TEXT,
            ts TEXT NOT NULL,
            seen INTEGER DEFAULT 0
        )""")
        conn.execute('CREATE INDEX IF NOT EXISTS idx_le_user_ip ON login_events(user_id, ip)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_le_seen ON login_events(seen, ts)')
        # 登录失败流水：只用于「同一 IP 连续 10 次失败锁 15 分钟」，成功登录即清空该 IP
        conn.execute("""CREATE TABLE IF NOT EXISTS login_fails(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT NOT NULL,
            username TEXT,
            ts TEXT NOT NULL
        )""")
        conn.execute('CREATE INDEX IF NOT EXISTS idx_lf_ip_ts ON login_fails(ip, ts)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_lf_ip_user_ts ON login_fails(ip, username, ts)')


def q1(sql, args=(), one=True):
    with db() as conn:
        cur = conn.execute(sql, args)
        row = cur.fetchone()
        return dict(row) if row else None


def qall(sql, args=()):
    with db() as conn:
        return [dict(r) for r in conn.execute(sql, args).fetchall()]


def execute(sql, args=()):
    with db() as conn:
        cur = conn.execute(sql, args)
        return cur.lastrowid


def set_setting(key, value):
    with db() as conn:
        conn.execute('INSERT INTO settings(key, value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',
                     (key, str(value)))


def get_setting(key, default=None):
    row = q1('SELECT value FROM settings WHERE key=?', (key,))
    return row['value'] if row else default
