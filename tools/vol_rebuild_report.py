# -*- coding: utf-8 -*-
"""D673 源卷坐标层重建进度报告（只读）。

用法：python tools/vol_rebuild_report.py [--out data/R18_重建进度.html]
"""
import argparse
import collections
import datetime
import html
import os
import sqlite3
import sys

ROOT = 'E:/jin/netclass'
sys.path.insert(0, ROOT)
import config  # noqa: E402

TPL = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>R18 源卷坐标层重建进度</title>
<style>
body{font:14px/1.7 -apple-system,"Microsoft YaHei",sans-serif;max-width:1080px;margin:32px auto;padding:0 20px;color:#1f2937}
h1{font-size:24px;border-bottom:2px solid #2563eb;padding-bottom:10px}
h2{font-size:18px;margin-top:30px;color:#1d4ed8}
table{border-collapse:collapse;width:100%%;margin:12px 0}
th,td{border:1px solid #d1d5db;padding:7px 10px;text-align:left}
th{background:#eff6ff}
.big{font-size:30px;font-weight:700;color:#2563eb}
.cards{display:flex;gap:16px;flex-wrap:wrap}
.card{flex:1;min-width:150px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:14px}
.card b{display:block;font-size:26px;color:#0f172a}
.small{color:#64748b;font-size:12px}
code{background:#f1f5f9;padding:1px 5px;border-radius:3px}
</style></head><body>
<h1>R18 公式塌陷题 · 源卷坐标层重建进度</h1>
<p class="small">生成时间 %(at)s ｜ 引擎 <code>tools/vol_rebuild.py</code> + <code>tools/vol_coords.py</code> ｜
口径：源卷 PDF 坐标层还原 + 页级 RapidOCR 公式补全 + token/锚点确定性匹配，只回填 R18 空位</p>
<div class="cards">
<div class="card"><b>%(fixed)s</b>已重建题</div>
<div class="card"><b>%(released)s</b>已精确回池</div>
<div class="card"><b>%(left)s</b>R18 活跃剩余</div>
<div class="card"><b>%(inpool)s</b>R18 在池</div>
<div class="card"><b>%(pool)s</b>在池题总数</div>
</div>
<h2>按卷进度（Top 25）</h2>
<table><tr><th>卷 id</th><th>重建题数</th><th>卷内 R18 剩余</th></tr>%(volt)s</table>
<h2>说明</h2>
<ul>
<li>重建只改 <code>stem</code>/<code>analysis</code> 的公式空位片段；答案、选项、图片、<code>question_fp</code> 一律不动。</li>
<li>公式来源必须可核实：坐标层 vector 分数线合成的 (A)/(B)，或页级 OCR 识别的分子/分母；再用中文锚点或数学 token 交集定位到本题对应行，<b>不做猜测式回填</b>。</li>
<li>逐题预跑 <code>qa.r18_formula_blank</code> 归零 + 中文重合校验；整行备份 <code>data/backup/d673_vol_rebuild_*.jsonl</code>，日志 <code>D673-VOLRB</code>。</li>
<li>清 <code>quality_flags</code> 后调 <code>D672_r18_hold.py --release</code> 精确回池，<code>manual_block</code> 同步移除。</li>
<li>残留散行（分子/分母孤立行）仍存在，属入库题目边界问题，需 PaddleOCR-VL 版面级重整，不在本轮范围。</li>
</ul>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'data', 'R18_重建进度.html'))
    a = ap.parse_args()
    c = sqlite3.connect(config.DB_PATH, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    fixed = c.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D673-VOLRB'").fetchone()[0]
    released = c.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D672-UNHOLD'").fetchone()[0]
    left = c.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='formula_blank' AND active=1").fetchone()[0]
    inpool = c.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                       "WHERE f.flag='formula_blank' AND f.active=1 AND q.pickable=1").fetchone()[0]
    pool = c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
    per = collections.Counter(r[0] for r in c.execute(
        "SELECT rid FROM q_review_log WHERE code='D673-VOLRB'"))
    remain = collections.Counter(r[0] for r in c.execute(
        "SELECT q.resource_id FROM quality_flags f JOIN questions q ON q.id=f.qid "
        "WHERE f.flag='formula_blank' AND f.active=1"))
    volt = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' %
                   (rid, n, remain.get(rid, 0)) for rid, n in per.most_common(25))
    d = {'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
         'fixed': format(fixed, ','), 'released': format(released, ','),
         'left': format(left, ','), 'inpool': inpool, 'pool': format(pool, ','),
         'volt': volt or '<tr><td colspan="3">暂无</td></tr>'}
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(TPL % d)
    print('已生成', a.out)
    print('重建 %d 题，回池 %d 题，R18 剩余 %d（在池 %d），在池总数 %d'
          % (fixed, released, left, inpool, pool))
    c.close()


if __name__ == '__main__':
    main()
