# Agent 工作总约定（HSR Achievement Agent）

本文件定义任何 AI 助手接手本工作区时必须遵守的硬性规范与文档加载策略。

**Python 解释器硬约定**：本工程一律使用内置 `.python\python.exe`（Python 3.13，依赖已安装）；严禁使用系统 `python`（3.15 不满足 `rapidocr-onnxruntime<3.13`，会报 `No module named 'cv2'`）。PowerShell / CMD 中可直接用 `.\python.cmd scripts\...` 转发到该解释器。

---

## 1. 开工前加载策略（两级加载，给上下文减负）

### 每次开工必读（轻量）
0. **冷启动门禁（Gate 0 · 首次使用必走）**：当前工程用途为**「二相乐园全收集」**（主视频 `BV19kcEz8E4r` + 本地抽帧/口播 `D:\desk\star-video\map\`，底稿见 [docs/二相乐园-宝箱全收集路线清单.md](docs/二相乐园-宝箱全收集路线清单.md)）。先检查 `config.local.json`、`scripts/calibration.json` 与该路线清单；任意一项缺失即**严禁直接进游戏跑图**，先按 [SETUP.md](SETUP.md) 完成初始化（不再要求个人未完成成就列表）。
1. **[docs/二相乐园-宝箱全收集路线清单.md](docs/二相乐园-宝箱全收集路线清单.md)**：按版本分 P 与区域汇总推进全收集，同时读取 [progress/status.md](progress/status.md) 当前停点（本工程唯一进度真值，严禁与 `AI_Sync/PROGRESS_SUMMARY.md` 其他账号串账）。严守三条铁律：**按锚点从头跟跑**（大地图不标普通战利品，按分 P/锚点切片推进）、**已收集即跳过**（到点单次观测 `F` 提示或看 1 张紧凑图，目标不在场即跳过，不在空点死磕）、**区域计数满即早停**（进图先记大地图战利品计数，计满即跳过剩余纯普通战利品，仅补尘灵/解谜/特定成就）。
2. **[progress/daily-plan.md](progress/daily-plan.md)**：仅当顶部状态为**「启用」**时，当日首次开工优先打卡并回写日期；状态为**「暂缓」**则直接跳过。
3. **[docs/sre-principles.md](docs/sre-principles.md)**：严守消除重复劳作、跨棒 2-Strike 硬熔断与可观测性先行准则。
4. **特定成就按需查卡**：常规宝箱/尘灵/解谜按路线清单与 `AI_Sync` 作战卡推进；仅当分 P 涉及路线清单 §四 的特定成就时，再查 `guides/<官方系列目录>/<成就ID>.md`（或 [guides/index.json](guides/index.json)），已有 `verified: true` 卡片直接复用。

### 按需查阅（用时再读，避免冷启动无谓消耗上下文）
| 场景 | 查阅文档 |
| --- | --- |
| 二相乐园单图作战卡 / 锚点图卡 / 浮脂配方 | 优先 `AI_Sync/battle_<地图>.md`（4.0 前 5 图无 `battle_` 时读 `AI_Sync/plan_<地图>.md`）· `AI_Sync/route_sheets/<地图>/` · `AI_Sync/RECIPE_INDEX.md`（按行号读配方库，勿通读全文） |
| 派发跑图执行子 Agent（`Model: "flash"`） | [docs/subagent-executor-spec.md](docs/subagent-executor-spec.md)（分级步数预算 + `+4` 步弹性收尾 + 开新不续旧 + 单棒看图上限） |
| 选用或编写跨任务工具 / 专项脚本 | [scripts/README.md](scripts/README.md)（优先复用 `tools/` 含 `guide_lookup.py`/`prep_view.py` 与 `tasks/`，不重复造轮子） |
| 查标准 5 步作业流程 / 固定坐标 / 标定细节 | [docs/workflow.md](docs/workflow.md) · [docs/control-manual.md](docs/control-manual.md) |
| 遇 UI 点击失效、传送异常、浮脂/玩法卡点 | [docs/lessons-learned.md](docs/lessons-learned.md)（按对应主题分组查阅） |

---

## 2. 攻略核对铁律（主视频 + 评论区 + 作战卡 + 以图搜帧）

- **主证据源固定**：`BV19kcEz8E4r`（https://www.bilibili.com/video/BV19kcEz8E4r/）及其评论区，配合共享目录 `AI_Sync/`（作战卡 `battle_<地图>.md` / `plan_<地图>.md`、锚点图卡 `route_sheets/`、浮脂配方索引 `RECIPE_INDEX.md`）与本地全量抽帧/口播 `D:\desk\star-video\map\`；迷路或断点接续优先用 `.\.python\python.exe scripts\tools\guide_lookup.py --from-screen --map <地图>` 以图搜帧定位，严禁派浏览器子代理手动刷视频。轻量采集：`node scripts/bili-guide.mjs --bvid BV19kcEz8E4r`。
- 看完 `cache/bili/BV19kcEz8E4r/` 关键帧拼图与热评，按需对照本地抽帧/转录，确认**精确大地图与楼层、精确传送锚点、锚点后罗盘方向与地标、交互对象与分支/前置条件**无矛盾后即可进游戏跟跑；仅当需补全路线清单 §四 的未建卡成就时，再按 [templates/guide-card.md](templates/guide-card.md) 写入 `guides/<系列ID>-<官方系列名>/<成就ID>.md` 并运行 `.\.python\python.exe scripts\validate_guides.py --rebuild-index` 校验。

---

## 3. 架构分工与低截图铁律（防上下文膨胀与断连）

- **主控与跑图执行严格分层**（详见 [docs/architecture.md](docs/architecture.md) 与 [docs/subagent-executor-spec.md](docs/subagent-executor-spec.md)）：
  - **主 Agent**：只负责读/写 `docs/二相乐园-宝箱全收集路线清单.md`、`guides/`、`progress/`、排期、派发任务、根因复盘与验收落盘；**禁止在主对话中反复 `read_file` 读取实时跑图截图（`cache/observe/latest.jpg`）**。
  - **执行子 Agent（`Model: "flash"`，短生命周期）**：同一时刻最多仅有 **1** 个实机执行子 Agent 在线（防抢窗口）；严守「开新不续旧」，结束后仅向主 Agent 回报简洁文字战报并释放截图上下文。
- **JSON 优先，非必要不看图**：实机移动首选 `.\.python\python.exe scripts\nav_ctrl.py ... --observe`，单独观测用 `.\.python\python.exe scripts\observe.py --json`；仅在岔路口、大地图或选项确认时用 `--save-observe` 读取 `~45–55 KB` 紧凑图（局部裁图/双图对比/30 张计数用 `scripts/tools/prep_view.py`）。
- **长会话定期 `/compact`**：若主对话不可避免累积了超过 **20–30 张图片**（如集中核对多组 B 站拼图后），应及时 `/compact` 释放旧图上下文。

---

## 4. 实机操控安全护栏

- **分阶段启动与前台窗口锁**：
  - **开工启动阶段**：用户明确指令开工而游戏未运行或停在启动器时，优先运行 `.\.python\python.exe scripts\nav_ctrl.py launch` 直接拉起 `StarRail.exe` 并进大世界。
  - **实机执行阶段**：所有键鼠必须通过 [scripts/nav_ctrl.py](scripts/nav_ctrl.py)（首选）或 [scripts/hsr_ctrl.ps1](scripts/hsr_ctrl.ps1)（兜底）发送；内置精确前台窗口锁，一旦用户切走窗口/接手桌面立即中止汇报，严禁抢桌面。
- **账号资产与 0 体力安全红线（绝对禁止触碰）**：
  1. **0 领取成就星琼**：严禁点击成就奖励或「一键领取」，全部留由用户自行领取；
  2. **0 动用后备开拓力与燃料**：严禁消耗后备开拓力、燃料或星琼换体力；
  3. **0 改动装备配置**：严禁拆卸、强化、分解或更换角色的遗器与光锥；
  4. **严苛 0 体力刷成就**：仅允许使用免费入口（每周 `0/3` 后的历战余响、忘却之庭、模拟/差分宇宙、货币战争、试用关等）；未经用户批准严禁刷消耗体力的凝滞虚影、饰品提取或多波次花萼。
- **全量攻克与合理暂缓范围**：不因操作门槛高而轻言放弃（2D 跳跃优先 `tools/jump2d_step.py`，浮脂配方用 `nav_ctrl.py combo:`，长循环下沉 `loop_runner.py` / 本地状态机）；仅客观受限于**跨日刷新、极低概率 RNG、强 60fps 纯反应极限或需好友实时互动**的条目可按规暂缓。

---

## 5. 止损、验收与收尾落盘

- **短棒接力 + 单点打穿**：子 Agent 严守 [docs/subagent-executor-spec.md](docs/subagent-executor-spec.md) 的分级步数预算与 `+4` 步弹性收尾缓冲；连续 2 棒无进展强制触发 2-Strike 熔断做 RCA，修复根因后原地接力打穿同一目标（已收集空点跳过除外，不按卡死触发熔断）。
- **验收证据**：常规收集以**大地图区域战利品计数上升、开箱/交互实机画面、浮脂涂鸦+大地图金图标双消失及核对分 P 乐园纪念币总数**为准（已收集空点以单次观测无目标为准）；路线清单 §四 涉及的特定成就保留游戏内解锁弹窗（`cache/observe/achievements/` 自动抓拍）与成就页核验。
- **收尾落盘**：每次会话结束或暂停前，必须更新 `progress/sessions/YYYY-MM-DD.md`、`progress/status.md`（及按需回填路线清单状态），并执行下方 **§6 自我反思闭环**。

---

## 6. 自我反思与持续进化闭环（Self-Evolution Loop）

- **强制触发时机**：① 触发止损/熔断或脚本出现误判/卡死后；② 每完成 1 个区域或 1–2 个分 P 批次、或会话收尾前；③ 同类手工操作重复 ≥ 3 轮或高耗时低效时。
- **固定反思 4 问与落盘去向**：
  1. **踩到了什么通用技术/机制坑？** → 按主题追加至公开的 [docs/lessons-learned.md](docs/lessons-learned.md)（不含个人 UID/昵称/绝对路径/日期）。
  2. **路线清单、作战卡或成就卡片是否需要更新？** → 优先将实机避坑与停点偏差回写至 [docs/二相乐园-宝箱全收集路线清单.md](docs/二相乐园-宝箱全收集路线清单.md) 或 `AI_Sync` 作战卡；凡涉及 `guides/` 成就经实机弹窗验收通关后，再回写对应卡片（`verified: true`、`✅ 实机验证通关`、避坑与 `scripts` 用法）并运行 `.\.python\python.exe scripts\validate_guides.py --rebuild-index`。
  3. **能否沉淀或升级自动化工具？** → 跨任务能力放入 `scripts/tools/`，单成就专项脚本放入 `scripts/tasks/`，并在改动后**强制同步登记到 [scripts/README.md](scripts/README.md)**。
  4. **本轮节奏、步数预算或策略还能怎么优化？** → 将过程复盘追加至本地忽略的 `progress/retrospectives.md`（模板见 [templates/retrospectives.md](templates/retrospectives.md)）。
- **记忆质量双护栏**：
  - **证据晋升门槛**：未证实的在线猜测仅记在 `progress/sessions/`，**仅经实机跑通或截图/日志证实的规律**才晋升写入 `guides/` 与 `docs/lessons-learned.md`，杜绝错误笔记毒害后续会话。
  - **容量预算与滚动归档**：保持顶层预加载轻量化（`AGENTS.md` 严控在 85 行内），收尾时对 `docs/lessons-learned.md` 合并去重并淘汰已过期版本条目，`progress/retrospectives.md` 常驻仅保留最近 **5 轮**（更早轮次滚动归档至 `progress/archive/`）。

## 当前执行规则（2026-12-28 生效，最高优先级）
1. **严格按视频顺序推进**：取消之前“跨图优先扫大世界战狸品、跳过管道关”的做法，严格按照攻略视频（`BV19kcEz8E4r` 分 P 与时间戳）的地图与点位顺序逐个收集，完成当前点位/地图后再进入下一个。
2. **单关 2 小时才跳过**：遇到卡关不要提前跳过或切图，只有同一关/点位累计卡关超过 **2 小时** 才允许跳过继续下一个。
3. **跳过必记录文件**：每次触发 2 小时跳过时，必须记录到 `progress/skipped.md`（及本节下方跳过索引），写明地图、点位编号、视频分 P 与时间戳、开始与跳过时间、卡关时长及最后状态/原因。
4. **安全约束不变**：严格 **0 体力 / 0 领星琼 / 0 改装备**。
