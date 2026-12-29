# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
P = r'E:\jin\netclass\题库检测规则.MD'
TEXT = """
**D259 执行记录（99 卷批量出池）**：99 卷 / 5,926 题整卷 `pickable=0`、`txt_bad=1`、`txt_reason='整卷重号·题干切碎'`；池内实际减少 833 条（其余原本已因无答案/选项坏出池），99 卷池内剩余 0。备份 `data\\backup\\D259_99卷出池_20261208_205534.json`（0.5 MB，含每卷 questions 的 pickable/txt_bad/txt_reason 原值，可逐卷回滚）。

**坑（必记）**：`quality_flags` 主键是 `(qid, flag)`，卷级 flag 用 `qid=0` 时**所有卷会互相覆盖**（首跑 99 卷只留下 1 条）。卷级 flag 的 flag 名必须带 rid，如 `align_bad_<rid>`；已把 99 卷 + 53644 重插为 100 条。
"""
with open(P, 'a', encoding='utf-8') as f:
    f.write(TEXT)
print('已追加，现 %d 行' % sum(1 for _ in open(P, encoding='utf-8')))
