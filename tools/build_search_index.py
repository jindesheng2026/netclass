# -*- coding: utf-8 -*-
"""题库搜索加速索引（FTS5 trigram）· 可选组件

中文子串检索（LIKE '%关键词%'）无法用普通 B-tree 索引。本脚本建立两张
FTS5 外部内容表，让「资料库搜索」和「题库搜题」在关键词 >=3 字时走
全文索引；2 字及以下仍自动降级为 LIKE（trigram 分词器不支持 2 字）。

用法（在项目根目录下执行）:
    python tools/build_search_index.py --status
    python tools/build_search_index.py --status --db copy.db
    python tools/build_search_index.py --build --dry-run --db copy.db
    python tools/build_search_index.py --build --db copy.db
    python tools/build_search_index.py --build --yes --backup-to data/app.db.bak_fts
    python tools/build_search_index.py --drop --yes

安全约定：
  * 首次 --build 会全量扫描题库（当前 76.9 万题/约 1 亿字），可能耗时数分钟，
    数据库文件会显著增大；请先备份或先在副本上演练。
  * 不直接改生产库时用 --db 指向副本；直接改默认库 data/app.db 需要 --yes。
  * --dry-run 只读打开数据库，只打印将要做的事，不做任何修改。
  * --backup-to 先用 SQLite 在线 backup API 备份到指定文件，再执行修改。
  * 建好后触发器会让后续入库/改题自动同步（UPDATE 只在 name/unit 或 stem
    真正变化时才重建该行，避免改其它字段也触发行级重建）。
  * 不建索引也不影响功能，搜索会自动降级为 LIKE。
"""
import argparse
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FTS = {
    'resources_fts': {
        'src': 'resources',
        'cols': ['name', 'unit'],
        'sql': ("name, unit, content='resources', content_rowid='id', tokenize='trigram'"),
    },
    'questions_fts': {
        'src': 'questions',
        'cols': ['stem'],
        'sql': ("stem, content='questions', content_rowid='id', tokenize='trigram'"),
    },
}


def default_db_path():
    """默认库路径与站点一致；只有真要连默认库时才导入 config/db。"""
    try:
        import db
        return db.DB_PATH
    except Exception:
        return os.path.join(ROOT, 'data', 'app.db')


def _exists(conn, name, kind='table'):
    return bool(conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type=? AND name=?", (kind, name)).fetchone())


def _table_cols(conn, table):
    if not _exists(conn, table):
        return set()
    return {r[1] for r in conn.execute('PRAGMA table_info(%s)' % table).fetchall()}


def _trigger_sql(conn, name):
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='trigger' AND name=?", (name,)).fetchone()
    return row[0] if row and row[0] else ''


def _legacy_bad_trigger(sql, name):
    """旧版脚本的 delete/update 触发器把列名写成了 (col1, col2, rowid, col1, col2)，
    真正执行删除/更新时会报 duplicate column name。这里识别并提示重建。"""
    return bool(sql) and "'delete'" in sql and (('%s, rowid' % name) not in sql)


def _file_size(path):
    try:
        n = os.path.getsize(path)
    except OSError:
        return 0
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return '%.1f%s' % (n, unit) if unit != 'B' else '%dB' % n
        n /= 1024.0


def connect(db_path, readonly=False):
    """只读模式用 URI mode=ro，保证 --status/--dry-run 不会写库。"""
    db_path = os.path.abspath(db_path)
    if not os.path.exists(db_path):
        raise SystemExit('数据库不存在: %s' % db_path)
    if readonly:
        uri = 'file:' + db_path.replace('\\', '/') + '?mode=ro'
        conn = sqlite3.connect(uri, uri=True, timeout=30)
        conn.execute('PRAGMA query_only=ON')
    else:
        conn = sqlite3.connect(db_path, timeout=30)
        conn.execute('PRAGMA busy_timeout=30000')
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA synchronous=NORMAL')
    conn.row_factory = sqlite3.Row
    return conn


def status(conn):
    for name, cfg in FTS.items():
        ok = _exists(conn, name)
        n = conn.execute("SELECT COUNT(*) FROM %s" % name).fetchone()[0] if ok else 0
        src_ok = _exists(conn, cfg['src'])
        src = conn.execute("SELECT COUNT(*) FROM %s" % cfg['src']).fetchone()[0] if src_ok else -1
        trig = sum(_exists(conn, '%s_%s' % (name, s), 'trigger')
                   for s in ('ai', 'ad', 'au'))
        bad = [s for s in ('ai', 'ad', 'au')
               if _legacy_bad_trigger(_trigger_sql(conn, '%s_%s' % (name, s)), name)]
        state = 'ON' if ok else 'OFF'
        if bad:
            state += '(触发器语法需重建)'
        print('%-16s %-18s entries=%-9s source=%-9s triggers=%d/3%s'
              % (name, state, n, src if src >= 0 else 'NO_SRC', trig,
                 '  旧触发器异常: %s' % ','.join(bad) if bad else ''))
    print('\n提示：关键词 >=3 字走索引，2 字及以下仍走 LIKE（属正常降级）。')


def _trigger_sqls(name, cfg):
    src, cols = cfg['src'], cfg['cols']
    col_list = ', '.join(cols)
    new_vals = ', '.join("COALESCE(new.%s,'')" % c for c in cols)
    old_vals = ', '.join("COALESCE(old.%s,'')" % c for c in cols)
    when = ' OR '.join('old.%s IS NOT new.%s' % (c, c) for c in cols)
    return {
        '%s_ai' % name: (
            "CREATE TRIGGER %s_ai AFTER INSERT ON %s BEGIN\n"
            "  INSERT INTO %s(rowid, %s) VALUES (new.id, %s);\n"
            "END" % (name, src, name, col_list, new_vals)),
        '%s_ad' % name: (
            "CREATE TRIGGER %s_ad AFTER DELETE ON %s BEGIN\n"
            "  INSERT INTO %s(%s, rowid, %s) VALUES ('delete', old.id, %s);\n"
            "END" % (name, src, name, name, col_list, old_vals)),
        '%s_au' % name: (
            "CREATE TRIGGER %s_au AFTER UPDATE ON %s\n"
            "WHEN %s\nBEGIN\n"
            "  INSERT INTO %s(%s, rowid, %s) VALUES ('delete', old.id, %s);\n"
            "  INSERT INTO %s(rowid, %s) VALUES (new.id, %s);\n"
            "END" % (name, src, when, name, name, col_list, old_vals,
                     name, col_list, new_vals)),
    }


def check_sources(conn):
    problems = []
    for name, cfg in FTS.items():
        cols = _table_cols(conn, cfg['src'])
        if not cols:
            problems.append('缺少源表 %s' % cfg['src'])
            continue
        missing = [c for c in cfg['cols'] if c not in cols]
        if missing:
            problems.append('%s 缺少列: %s' % (cfg['src'], ', '.join(missing)))
    if problems:
        raise SystemExit('无法建索引：' + '；'.join(problems))


def build(conn, dry_run=False):
    check_sources(conn)
    for name, cfg in FTS.items():
        src_n = conn.execute("SELECT COUNT(*) FROM %s" % cfg['src']).fetchone()[0]
        if dry_run:
            print('[dry-run] 将重建 %s（源表 %s %d 行，列 %s），并创建 ai/ad/au 触发器'
                  % (name, cfg['src'], src_n, ', '.join(cfg['cols'])))
            continue
        print('\n[%s] 建立索引...' % name)
        t0 = time.time()
        triggers = _trigger_sqls(name, cfg)
        try:
            conn.execute('BEGIN IMMEDIATE')
            # 外部内容表的 delete 触发器要用 'delete' 特殊命令；先删旧对象保证幂等
            for s in ('ai', 'ad', 'au'):
                conn.execute('DROP TRIGGER IF EXISTS %s_%s' % (name, s))
            conn.execute('DROP TABLE IF EXISTS %s' % name)
            conn.execute('CREATE VIRTUAL TABLE %s USING fts5(%s)' % (name, cfg['sql']))
            conn.execute('INSERT INTO %s(rowid, %s) SELECT id, %s FROM %s'
                         % (name, ', '.join(cfg['cols']),
                            ', '.join("COALESCE(%s,'')" % c for c in cfg['cols']),
                            cfg['src']))
            for _tname, sql in triggers.items():
                conn.execute(sql)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        n = conn.execute('SELECT COUNT(*) FROM %s' % name).fetchone()[0]
        print('  %d 条，用时 %.1fs' % (n, time.time() - t0))
    if dry_run:
        print('\n[dry-run] 未修改数据库。')
    else:
        print('\n完成。搜索代码会自动检测索引；无需重启（下次请求即生效）。')


def drop(conn, dry_run=False):
    for name in FTS:
        objs = [o for o in ('%s_ai' % name, '%s_ad' % name, '%s_au' % name, name)
                if _exists(conn, o, 'trigger') or _exists(conn, o, 'table')]
        if dry_run:
            print('[dry-run] 将删除: %s' % (', '.join(objs) or '（无）'))
            continue
        for s in ('ai', 'ad', 'au'):
            conn.execute('DROP TRIGGER IF EXISTS %s_%s' % (name, s))
        conn.execute('DROP TABLE IF EXISTS %s' % name)
    if dry_run:
        print('\n[dry-run] 未修改数据库。')
        return
    conn.commit()
    print('已删除搜索索引与触发器。')


def backup_db(src_path, dst_path):
    """用 SQLite 在线 backup API 备份；不覆盖已存在的目标文件。"""
    src_path, dst_path = os.path.abspath(src_path), os.path.abspath(dst_path)
    if src_path == dst_path:
        raise SystemExit('备份路径不能与源数据库相同')
    if os.path.exists(dst_path):
        raise SystemExit('备份目标已存在，拒绝覆盖: %s' % dst_path)
    src = connect(src_path, readonly=True)
    dst = sqlite3.connect(dst_path)
    try:
        t0 = time.time()
        src.backup(dst)
        print('已备份到 %s（%s，用时 %.1fs）' % (dst_path, _file_size(dst_path), time.time() - t0))
    finally:
        dst.close()
        src.close()


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--status', action='store_true', help='查看索引状态（只读）')
    g.add_argument('--build', action='store_true', help='创建/重建索引')
    g.add_argument('--drop', action='store_true', help='删除索引')
    ap.add_argument('--db', default=None, help='数据库路径（默认 data/app.db）')
    ap.add_argument('--dry-run', action='store_true',
                    help='只检查并打印计划，不修改数据库（可配合 --build/--drop）')
    ap.add_argument('--yes', action='store_true',
                    help='确认修改默认生产库 data/app.db（建议先备份或先用 --db 副本演练）')
    ap.add_argument('--backup-to', default=None,
                    help='修改前先用 SQLite backup API 备份到该路径（不覆盖已有文件）')
    a = ap.parse_args(argv)

    db_path = os.path.abspath(a.db or default_db_path())
    is_default = os.path.abspath(db_path) == os.path.abspath(default_db_path())
    modifying = a.build or a.drop
    if modifying and not a.dry_run and is_default and not a.yes:
        print('拒绝直接修改默认生产库: %s' % db_path)
        print('请先备份或复制副本演练（--db 指向副本可跳过本确认）；')
        print('确认要直接改默认库时加 --yes，或使用 --backup-to 先在线备份。')
        return 2

    print('数据库: %s (%s)' % (db_path, _file_size(db_path)))
    if modifying and not a.dry_run and a.backup_to:
        backup_db(db_path, a.backup_to)
    conn = connect(db_path, readonly=(a.status or a.dry_run))
    try:
        if a.status:
            status(conn)
        elif a.build:
            build(conn, dry_run=a.dry_run)
        else:
            drop(conn, dry_run=a.dry_run)
    finally:
        conn.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
