# -*- coding: utf-8 -*-
"""数据库每日自动备份（SQLite 在线备份，不影响网站读写）"""
import os
import sqlite3
import datetime
import threading
import time

import db
import config

BACKUP_DIR = r'D:\备份\netclass'
KEEP = 15


def backup_once():
    src_path = db.DB_PATH
    if not os.path.exists(src_path):
        return None
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
    target = os.path.join(BACKUP_DIR, 'app-%s.db' % stamp)
    src = sqlite3.connect(src_path, timeout=30)
    dst = sqlite3.connect(target)
    try:
        with dst:
            src.backup(dst)
    finally:
        dst.close()
        src.close()
    size_mb = round(os.path.getsize(target) / 1048576.0, 1)
    db.set_setting('backup_last', target)
    db.set_setting('backup_last_time', datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))
    db.set_setting('backup_last_size', size_mb)
    _prune()
    print('[backup] %s (%.1fMB)' % (target, size_mb), flush=True)
    return target


def _prune():
    files = sorted(f for f in os.listdir(BACKUP_DIR) if f.startswith('app-') and f.endswith('.db'))
    for fn in files[:-KEEP]:
        try:
            os.remove(os.path.join(BACKUP_DIR, fn))
        except Exception:
            pass


def _need_backup(hours=24):
    """启动时只在距上次备份超过 hours 小时才备份，避免反复重启刷出一堆同样的文件"""
    try:
        t = db.q1('SELECT value FROM settings WHERE key=?', ('backup_last_time',))['value']
    except Exception:
        return True
    if not t:
        return True
    try:
        last = datetime.datetime.strptime(t, '%Y-%m-%d %H:%M')
    except Exception:
        return True
    return (datetime.datetime.now() - last).total_seconds() >= hours * 3600 - 3600


def _loop(hours=24):
    # 启动时按需补一份，之后每 24 小时一次
    if _need_backup(hours):
        try:
            backup_once()
        except Exception as e:
            print('[backup] 首次备份失败：%s' % e, flush=True)
    while True:
        time.sleep(hours * 3600)
        try:
            backup_once()
        except Exception as e:
            print('[backup] 失败：%s' % e, flush=True)


def start(hours=24):
    t = threading.Thread(target=_loop, args=(hours,), daemon=True, name='auto-backup')
    t.start()
    return t


def info():
    d = {}
    for k in ('backup_last', 'backup_last_time', 'backup_last_size'):
        try:
            d[k] = db.q1('SELECT value FROM settings WHERE key=?', (k,))['value']
        except Exception:
            d[k] = ''
    try:
        n = len([f for f in os.listdir(BACKUP_DIR) if f.startswith('app-') and f.endswith('.db')])
    except Exception:
        n = 0
    d['backup_count'] = n
    d['backup_dir'] = BACKUP_DIR
    return d


if __name__ == '__main__':
    # 命令行手动备份：python backup.py
    p = backup_once()
    print('已备份：%s' % p)
