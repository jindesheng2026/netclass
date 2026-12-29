import io
add = u"""
**83.7 执行结果（2026-12-13）**
`_qedge_out.py apply` 已写库：出池 **359 条 / 212 卷**，标记 `txt_bad=题干内嵌下一题(切块错位)`，备份表 `_qedge_bak` 359 行（qid/rid/原 stem/原 pickable/原 txt_bad）。池内 767,461 → **767,102**；总题 1,145,298 不变。复检 `_qedge_out.py` dry 再扫 → **0 条**（池内一次清干净）。
回滚：`python _qedge_rb.py`（all）或 `python _qedge_rb.py qid,qid`，回写 stem/pickable/txt_bad。
坑：`_qedge_out.py` 二次 dry 会把清单 CSV 覆盖成空（同 §81），重建用 `_qedge_out_csv.py`（从 `_qedge_bak` 反推）。
"""
with io.open(r'E:\jin\netclass\解析规则.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')
