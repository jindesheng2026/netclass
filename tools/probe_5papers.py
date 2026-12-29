# -*- coding: utf-8 -*-
r"""probe_5papers.py —— 5 卷「重解析对照」实验
对指定卷用当前 parser 重解析（不写库，产物落临时目录），与库内现状对比。
用法: python tools\probe_5papers.py 731120 732244 737721 738324 730190
"""
import os, sys, re, sqlite3, tempfile, time

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)
import parser, textkit

DB = os.path.join(ROOT, 'data', 'app.db')
TMP = tempfile.mkdtemp(prefix='reparse5_')
parser.MEDIA_DIR = TMP
FF = chr(0xFFFD)

RIDS = [int(x) for x in sys.argv[1:]] or [731120, 732244, 737721, 738324, 730190]


def metrics(stems):
    txt = ''.join(stems)
    return {
        'n': len(stems),
        'len': sum(len(s) for s in stems),
        'fffd': txt.count(FF),
        'op': len(re.findall(r'[-+]\s[-+]', txt)),
        'sqrt': txt.count('√ '),
        'img': txt.count('【IMG'),
        'cn': len(re.findall(r'[\u4e00-\u9fa5]', txt)),
    }


def main():
    c = sqlite3.connect(DB, timeout=120); c.row_factory = sqlite3.Row
    print('重解析产物目录:', TMP)
    for rid in RIDS:
        r = c.execute("select * from resources where id=?", (rid,)).fetchone()
        if not r:
            print('\n卷%d 不存在' % rid); continue
        old = [x[0] or '' for x in c.execute("select stem from questions where resource_id=?", (rid,))]
        mo = metrics(old)
        print('\n' + '=' * 78)
        print('卷%d %s' % (rid, (r['name'] or '')[:44]))
        print('  库内: 题%3d 字%6d FFFD%4d 空运算符%3d √空格%2d 图%2d 中文%6d' %
              (mo['n'], mo['len'], mo['fffd'], mo['op'], mo['sqrt'], mo['img'], mo['cn']))
        if not os.path.exists(r['path']):
            print('  文件缺失，跳过'); continue
        t0 = time.time()
        try:
            st, qs, msg, quality = parser.parse_resource(dict(r))
        except Exception as e:
            print('  重解析异常: %s: %s' % (type(e).__name__, e)); continue
        new = [(q.get('stem') or '') for q in qs]
        mn = metrics(new)
        na = sum(1 for q in qs if q.get('has_answer'))
        print('  重解析(%s, %.0fs, 质量%s): 题%3d 答%3d 字%6d FFFD%4d 空运算符%3d √空格%2d 图%2d 中文%6d' %
              (st, time.time() - t0, quality, mn['n'], na, mn['len'], mn['fffd'], mn['op'], mn['sqrt'], mn['img'], mn['cn']))
        # 判读
        verdict = []
        if mn['fffd'] == 0 and mo['fffd'] > 0: verdict.append('FFFD 归零')
        if mn['fffd'] > 0 and mo['fffd'] > 0: verdict.append('FFFD 仍在')
        if mn['cn'] > mo['cn'] * 1.05: verdict.append('中文增 %d 字' % (mn['cn'] - mo['cn']))
        if mn['img'] < mo['img']: verdict.append('图占位减少 %d' % (mo['img'] - mn['img']))
        if mn['len'] < mo['len'] * 0.85: verdict.append('文本大幅变短')
        print('  → %s' % ('；'.join(verdict) or '无实质变化'))
        # 抽 2 条对比
        for i, q in enumerate(qs[:2]):
            s = (q.get('stem') or '')
            print('    新题%d: %s' % (i + 1, re.sub(r'\s+', ' ', s)[:110]))
        if old[:2]:
            for i, s in enumerate(old[:2]):
                print('    旧题%d: %s' % (i + 1, re.sub(r'\s+', ' ', s)[:110]))
    try:
        textkit.close_word()
    except Exception:
        pass
    c.close()


if __name__ == '__main__':
    main()
