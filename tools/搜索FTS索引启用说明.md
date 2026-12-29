# 搜索 FTS 索引启用说明（不直接改生产大库）

## 为什么需要

`app.py` 的 `/search`（题库搜题）与资料库搜索在关键词 ≥3 字时优先走 FTS5 trigram 索引；
索引表不存在时自动退回 `LIKE '%关键词%'`。当前 `data/app.db` 里
`questions_fts` / `resources_fts` **均未建立**，实测对 `questions.stem` 做一次
`LIKE '%一次函数%'` 的 COUNT 需要 1.3–1.6 秒，加上分页查询一次搜索约 3 秒。

建索引后：
- `questions_fts`：`questions.stem`（约 76.9 万行）
- `resources_fts`：`resources.name, resources.unit`（约 5.4 万行）
- 2 字及以下关键词仍正常降级为 LIKE（trigram 不支持 2 字），属预期行为。
- 索引由触发器随入库/改题自动同步；后续大批量导入后可再 `--build` 重建。

## 先在副本上验证（推荐，不碰 data/app.db）

```powershell
cd E:\jin\netclass

# 1) 查看当前生产库索引状态（只读）
python tools\build_search_index.py --status

# 2) 复制一份副本（1.5GB 左右，确认磁盘余量；也可用 sqlite3 .backup / backup.py）
Copy-Item data\app.db data\app_fts_test.db

# 3) 在副本上建索引（不会动 data/app.db）
python tools\build_search_index.py --db data\app_fts_test.db --build
python tools\build_search_index.py --db data\app_fts_test.db --status
```

验证副本 `entries` 约等于源表行数、`triggers=3/3`、搜索 SQL 走索引后，再执行生产。
如需回退副本：`python tools\build_search_index.py --db data\app_fts_test.db --drop`。

## 生产库执行步骤（人工确认后）

1. 先备份生产库：`python backup.py`，或停站后复制 `data\app.db` 到备份目录；
   建议在低峰/无人组卷时执行。
2. 建索引（首次会全量扫描 76.9 万题，耗时约数分钟，数据库会增大）：

```powershell
cd E:\jin\netclass
python tools\build_search_index.py --build
python tools\build_search_index.py --status
```

3. 无需重启服务：应用下次请求自动检测到 `questions_fts`/`resources_fts` 后走索引。
4. 回退：`python tools\build_search_index.py --drop`（只删索引表与触发器，不改题目/资源）。

## 注意事项

- 建索引会写 `data/app.db`（新增 `*_fts` 虚表、`*_fts_ai/ad/au` 触发器），
  属于数据变更，不是代码变更；本次修复交付**未执行**生产 `--build`，等主人确认后再跑。
- 索引会额外占用磁盘（trigram 对长题干体积较大），执行前看 `data\` 剩余空间。
- 若后续重跑 `tools\build_pickable.py` / 批量导入，FTS 触发器会自动同步增删题；
  大批量 `DELETE`/重建后建议再跑一次 `--build` 保证一致。
- 本说明对应的脚本入口：`tools/build_search_index.py --status|--build|--drop [--db PATH]`。
