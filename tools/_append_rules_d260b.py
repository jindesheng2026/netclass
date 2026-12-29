# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
P = r'E:\jin\netclass\题库检测规则.MD'
TEXT = """
**D260 执行记录（2026-12-08 21:19）**：清空壳 3,700 条（`stem LIKE '（题干缺失%'` 且 answer、analysis 均空），questions 总数 1,054,941 → **1,051,241**；池内 791,869 不变（空壳本就 `pickable=0`）。删除前引用核查：answers / question_clean_archive / manual_block / question_fp 均 0 引用，quality_flags 有 80 条题级 flag → 随题一并清，删后悬空 qid 0。备份 `data\\backup\\D260_空壳3716_20261208_211916.json`（3,700 条原值）。

**留存的 334 条**：318 条 answer 非空 + 16 条 answer 空但 analysis 非空，均是"答案/解析唯一载体"，不删。

**验收**：44506 由 80 题/80 答案恢复为 **40/40**；42190 37 题、51394 124 题；`/paper/<rid>` 均 200，卷面不再出现占位行；`/library` 200。

**新暴露的问题（记录，未处置）**：42190 等"（有答案）"卷，答案段被切成占位题后，**真题干上只剩 3/37 有答案**——即"答案段没落回对应题"。这类卷需再做一次"答案段按题号回填"，否则会被当成"有答案卷"但实际大量缺答案。
"""
with open(P, 'a', encoding='utf-8') as f:
    f.write(TEXT)
print('已追加，现 %d 行' % sum(1 for _ in open(P, encoding='utf-8')))
