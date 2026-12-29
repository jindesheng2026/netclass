# -*- coding: utf-8 -*-
"""兼容入口：pickable 全量回填已迁到 tools/rebuild_pickable.py（2026-12-29）。

旧实现只按 pick_rules.cond（SQL）重算，不含答案纯图/页码页脚等 Python 规则，
也不会保留 active sev>=1 出池标记，直接跑可能把历史压下去的题重新放开。
现在统一转发到安全脚本：默认 dry-run，--apply 默认只收窄，--copy-to 可先在副本验证。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rebuild_pickable import main  # noqa: E402

if __name__ == '__main__':
    print('提示：已转发到 tools/rebuild_pickable.py（默认 dry-run；--apply 写库前自动备份）', flush=True)
    raise SystemExit(main())
