# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
p = r"E:\jin\netclass\题库检测规则.MD"
add = """

## D186 根目录清理：一次性脚本归档、解析中间图删除（2026-12-06）

**背景**：根目录 23,700 个文件，看着像垃圾场。**不能整体删**——`app.py`/`db.py`/`parser.py` 等 49 个模块就住在根目录、被 Flask 直接 import。

**核查（删之前逐条验证引用，全部为 0）**：
1. 题目图片走 `config.MEDIA_DIR = data\\media\\<rid>\\<name>`，`images` 字段里是 `p<rid>_<seq>.png` 这种名字，与根目录 `scan_*`/`tablefill_*`/`x_*`/`r_*`/`diag_*` 不同前缀。
2. `questions.images LIKE '%scan_%'/'%tablefill_%'/'%x_%'/'%r_%'/'%diag_%'` 全是 0 条；题干/解析/答案里 `【IMG:scan_…】` 等也是 0 条。
3. `images` 里确有 `.emf` 20 条、`.tiff` 236 条，但都是 `p43712_003.emf` 这类 media 内文件，`_media_name()` 会换成同名 png；实测 43,365 个 emf/tiff/wmf 引用在 media 里 0 缺失。
4. 全部 `.py` 的 import 汇总，命中根目录模块 49 个；tools 下脚本另用 `sys.path.insert` 引根模块，并集仍是这 49 个。无 `__import__` 动态加载本地模块。
5. `grep` 全库代码，没有任何一行生成或读取 `scan_%d`/`diag_%d`/`x_%d` 这类文件名——这些图是早期版本解析脚本留在 CWD 的孤儿，脚本本身已不在。

**执行**：
- 897 个一次性脚本 → `tools\\_archive\\py_20261206\\`（1.6 MB），清单 `tools\\_archive\\归档清单_脚本_20261206.csv`。
- 22,738 个中间图（png/jpg/jpeg/emf/wmf/bmp/tiff/gif）→ **直接删除**，804 MB，清单 `tools\\_archive\\归档清单_中间图_20261206.csv`（含原名与大小，需要时可按原 docx 重抽）。
- 根目录 23,700 → 63 个：49 模块 + 6 运维脚本（guard/ensure_server/ensure_tunnel/quiet_run/start/启动网站）+ 8 文档。
- 空日志 `tmp_45286.err/out` 一并删。

**验证**：重启 200；全站冒烟 0 异常；抽查 #15（png 图）、#757918（emf 引用）、#69979（tiff 引用）三题页面与图片均 200。

**规矩（以后照此办）**：解析脚本的中间产物一律写 `data\\_scratch\\` 或 `tempfile.mkdtemp()`，不许落在项目根目录。根目录只放模块、运维脚本、文档。
"""
s = io.open(p, encoding="utf-8").read()
io.open(p, "w", encoding="utf-8").write(s.rstrip() + add)
print("规则行数", len(io.open(p, encoding="utf-8").read().splitlines()))
