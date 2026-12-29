# -*- coding: utf-8 -*-
"""批量跑 30 卷 OCR 试点，汇总 CSV"""
import json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocr_paper_parse as op

ROOT = r'E:\jin\netclass'
picks = json.load(open(os.path.join(ROOT, 'data', 'export', 'ocr试点_30卷名单.json'), encoding='utf-8'))
rows = []
t_all = time.time()
for i, rec in enumerate(picks, 1):
    t = time.time()
    try:
        r = op.build_paper(rec)
    except Exception as e:
        print('%2d. 卷%s 失败 %s' % (i, rec['id'], str(e)[:80]), flush=True)
        traceback.print_exc()
        continue
    print('%2d. 卷%-7s %2d页 OCR%2d题 答案%2d 缺号%-12s %-5s %-6s %s  %.0fs' % (
        i, rec['id'], r['ocr_pages'], r['n_stem'], r['n_ans'], str(r['seq_gaps'][:5]),
        r['edition'] or '-', r['grade'] or '-', (rec['name'] or '')[:30], time.time() - t), flush=True)
    rows.append(r)
    with open(os.path.join(ROOT, 'data', 'export', 'ocr试点', '_summary.json'), 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
print('完成 %d 卷，用时 %.0f 分钟' % (len(rows), (time.time() - t_all) / 60))
