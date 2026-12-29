# -*- coding: utf-8 -*-
"""备份可用性演练：拿最新备份当"出事后的库"验证能不能真顶上

只读备份副本，不动主库、不写备份目录。
用法：python tools/audit_backup.py [备份目录]
"""
import glob
import os
import shutil
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, 'data', 'app.db')
BDIR = sys.argv[1] if len(sys.argv) > 1 else r'D:\备份\netclass'

ok = fail = 0
bad = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        bad.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def counts(path):
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    d = {}
    for t in ('users', 'resources', 'questions', 'exams', 'answers', 'redeem_codes'):
        try:
            d[t] = c.execute('SELECT COUNT(*) FROM %s' % t).fetchone()[0]
        except sqlite3.Error:
            d[t] = -1
    d['_tables'] = c.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
    c.close()
    return d


def main():
    print('1) 备份目录')
    chk('目录存在', os.path.isdir(BDIR), BDIR)
    files = sorted(glob.glob(os.path.join(BDIR, 'app-*.db')))
    chk('有备份文件', len(files) > 0, '%d 份' % len(files))
    if not files:
        return 1
    newest = files[-1]
    mt = os.path.getmtime(newest)
    import time as _t
    age_h = (_t.time() - mt) / 3600.0
    chk('最新备份 24 小时内', age_h < 24, '%s（%.1f 小时前）' % (os.path.basename(newest), age_h))
    chk('备份数量不超保留上限 15', len(files) <= 15, '%d 份' % len(files))
    size_mb = os.path.getsize(newest) / 1048576.0
    chk('备份体积接近主库', size_mb > 900, '%.1f MB' % size_mb)

    print('\n2) 备份文件完整性')
    tmp = os.path.join(ROOT, 'data', '_restore_test.db')
    if os.path.exists(tmp):
        os.remove(tmp)
    shutil.copy2(newest, tmp)
    c = sqlite3.connect(tmp)
    r = c.execute('PRAGMA quick_check').fetchone()[0]
    c.close()
    chk('quick_check 通过', r == 'ok', r)

    print('\n3) 备份 vs 主库 关键计数')
    bc = counts(tmp)
    mc = counts(MAIN)
    print('  表数 %d（主库 %d）' % (bc['_tables'], mc['_tables']))
    chk('表数一致', bc['_tables'] == mc['_tables'], '')
    for t in ('users', 'resources', 'redeem_codes'):
        same = bc[t] == mc[t]
        chk('%s 行数一致' % t, same, '%d vs 主库 %d' % (bc[t], mc[t]))
    for t in ('exams', 'answers'):
        # 主库做过脏数据清理时会比旧备份少，只要备份不少即可
        chk('%s 备份不少于主库' % t, bc[t] >= mc[t], '%d vs 主库 %d' % (bc[t], mc[t]))
    print('  questions：备份 %d / 主库 %d（清理前后会不同，属正常）' % (bc['questions'], mc['questions']))
    chk('备份题目数在主库±3%内', abs(bc['questions'] - mc['questions']) <= mc['questions'] * 0.03,
        '差 %d' % (bc['questions'] - mc['questions']))

    print('\n4) 备份里的账号能用')
    c = sqlite3.connect(tmp)
    c.row_factory = sqlite3.Row
    u = c.execute("SELECT username,role,password_hash FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()
    chk('有老师账号', u is not None, u['username'] if u else '')
    chk('密码哈希非空', bool(u and u['password_hash']), '')
    st = c.execute("SELECT COUNT(*) FROM users WHERE role='student' AND approved=1").fetchone()[0]
    chk('已开通学员数正常', 0 < st <= 100, '%d 人' % st)
    c.close()

    print('\n5) 收尾')
    os.remove(tmp)
    chk('演练副本已删除', not os.path.exists(tmp), '')
    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
