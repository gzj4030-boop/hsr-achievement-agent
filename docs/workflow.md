# 标准作业流程（SOP）

每次启动一轮二相乐园全收集（或特定成就清理），按以下 5 步推进（规范与安全红线详见 [AGENTS.md](../AGENTS.md)）：

## Step 1：按分 P 与锚点选段（Segment Selection）
1. 读取 [progress/status.md](../progress/status.md)（本工程唯一进度真值，严禁与 `AI_Sync/PROGRESS_SUMMARY.md` 其他账号串账）、[docs/二相乐园-宝箱全收集路线清单.md](二相乐园-宝箱全收集路线清单.md) 与 [progress/daily-plan.md](../progress/daily-plan.md)（仅启用时打卡），按版本分 P 与单图锚点切片划分本轮段落（每次 1 个锚点片区或 2–4 个连续点位）。
2. 读取对应地图作战卡（优先 `AI_Sync/battle_<地图>.md`，4.0 前 5 图无 `battle_` 时读 `AI_Sync/plan_<地图>.md`）；若涉及浮脂溯源，按 `AI_Sync/RECIPE_INDEX.md` 精确行号局部读配方（勿通读整文件）；仅涉及路线清单 §四 特定成就时再查 `guides/` 卡片。
3. 查 [scripts/README.md](../scripts/README.md)，确认可直接复用的通用助手（`teleport.py` / `guide_lookup.py` / `prep_view.py` / `jump2d_step.py` / `nav_ctrl.py combo:`）。

## Step 2：主视频 + 评论区 + 离线拼图核对（Guide Verification）
1. 以 `BV19kcEz8E4r`（https://www.bilibili.com/video/BV19kcEz8E4r/）及其评论区为主证据源，配合 `AI_Sync/route_sheets/<地图>/` 与本地全量抽帧/口播 `D:\desk\star-video\map\`；严禁浏览器子代理手刷视频。轻量采集：
   ```powershell
   node scripts/bili-guide.mjs --bvid BV19kcEz8E4r
   ```
2. **新浮脂 / 新战狸品硬门禁**：打未收录的新浮脂溯源或新战狸品前，必先离线看 1 张原视频拼图摸清真路线、旋转与机关顺序后再进场，绝不盲试。
3. 确认精确大地图、楼层、传送锚点名、罗盘方向与地标无矛盾后即可进游戏跟跑；仅补全路线清单 §四 中未建卡成就时，按 [templates/guide-card.md](../templates/guide-card.md) 写入 `guides/<系列ID>-<官方系列名>/<成就ID>.md` 并运行 `.\.python\python.exe scripts\validate_guides.py --rebuild-index` 校验。

## Step 3：执行前环境自检（Pre-flight Check）
1. 游戏未运行时，用 `.\.python\python.exe scripts\nav_ctrl.py launch` 直接拉起客户端进大世界。
2. 运行 `.\.python\python.exe scripts\nav_ctrl.py preflight` 校验管理员权限与前台窗口锁，并用 `.\.python\python.exe scripts\observe.py --json` 确认处于安全探索界面。
3. 进图先按 `M` 点左上角下拉箭头记录当前「战利品 / 战狸品」分类计数，确立区域计满早停基准。

## Step 4：分层实机执行与止损（Execution）
1. **单线派发 + 开新不续旧**：同一时刻仅保留 1 个 `flash` 子 Agent（严格按 [subagent-executor-spec.md](subagent-executor-spec.md) 的分级步数预算、`+4` 步弹性收尾与单棒看图 ≤30 张执行）；正常跑完一棒一律开新子会话接力，不 `resume` 旧会话滚雪球。
2. **三条跑图铁律与工具下沉**：
   - 按锚点从头跟跑（`tools/teleport.py`），到点单次观测快判、已收集空点即跳过，区域战利品计满即早停普通箱（仅补尘灵/浮脂/解谜/特定成就）；
   - 迷路或连续 4–6 步未接近目标，先跑 `tools/guide_lookup.py --from-screen --map <地图> --json` 以图搜帧定位；
   - 浮脂溯源用 `nav_ctrl.py combo:` 跑配方，二次元 JUMP 用 `tools/jump2d_step.py`，局部裁图/双图对比/30 张预算计数用 `tools/prep_view.py`。
3. **2-Strike 硬熔断**：同一非空点卡点连续 2 棒无进展立刻停棒进入 RCA（补查原视频帧 / 诊断图 / 离线复现），修完根因再原地接力打穿（已收集空点跳过除外）。

## Step 5：验收、记账与自进化闭环（Verification & Self-Evolution）
1. **双轨验收**：常规收集以大地图区域分类计数上升、开箱实机、浮脂「墙面涂鸦消失 + 大地图金拼图图标消失」双验收及核对分 P 乐园纪念币总数为准；路线清单 §四 特定成就以解锁弹窗（`cache/observe/achievements/` 自动抓拍）与成就页核验为准。
2. 更新本地 `progress/sessions/YYYY-MM-DD.md` 与 `progress/status.md`（按需回填路线清单状态）。
3. 执行 [AGENTS.md §6](../AGENTS.md) 反思闭环：
   - 通用技术/机制坑 → 按主题追加至 [lessons-learned.md](lessons-learned.md)；
   - 路线偏差/避坑 → 回写路线清单或作战卡；涉及 `guides/` 成就通关 → 卡片转正 `verified: true` 后跑 `.\.python\python.exe scripts\validate_guides.py --rebuild-index`；
   - 新增/升级脚本 → 同步登记到 [scripts/README.md](../scripts/README.md)；
   - 深度节奏复盘 → 追加至本地 `progress/retrospectives.md`。
