# HSR Achievement Agent（星穹铁道二相乐园全收集工具箱）

面向 AI Agent 的《崩坏：星穹铁道》**二相乐园全收集**（宝箱 / 战狸品 / 浮脂溯源 / 二次元 JUMP 管道关）、攻略核对与 Windows 实机自动执行框架（兼含原成就查漏能力）。

- **四层解耦架构**：将「个人成就账本（本地忽略）」「公共单成就攻略卡片库」「低延迟视觉感知与 Win32 控键引擎」「主控 / 短生命周期子 Agent 执行协议」彻底分层。
- **低上下文 / 低延迟操控**：以纯 JSON 状态观测（小地图朝向、光流位移、RapidOCR `F` 提示、战斗 HUD 满能量判定、成就弹窗自动抓拍）取代高频高清截图，将单步响应压缩至毫秒级。
- **基于与致谢**：本项目在 [RobertLou/hsr-achievement-agent](https://github.com/RobertLou/hsr-achievement-agent) 基础上修改，感谢原作者开源；同时沿用其致谢——借鉴 [star-rail-collect-kit](https://github.com/adlsdztony/star-rail-collect-kit) 的文档约定与账本分离思想，以及 [hsr-currency-wars-agent](https://github.com/64673a/hsr-currency-wars-agent) 的 AI 视觉游玩星铁工具化思路。

> **🚀 新用户一句话上手（完整步骤见 [SETUP.md](SETUP.md)）**
>
> 以**管理员权限**打开任意 AI 编程工具（Antigravity / Claude Code / Cursor / Codex），直接发送：
> ```text
> 帮我克隆 github.com/RobertLou/hsr-achievement-agent，按 SETUP.md 配好环境并以二相乐园全收集为目标开工。
> ```
> [AGENTS.md](AGENTS.md) 与 [CLAUDE.md](CLAUDE.md) 已内置冷启动门禁：当前用途为**「二相乐园全收集」**（主视频 `BV19kcEz8E4r` + 本地抽帧/口播），首次运行引导完成依赖安装、游戏路径探测、路线清单准备与视角标定，不再要求个人未完成成就列表。

> **⚠️ 环境前提与免责声明**
> - **默认分辨率**：视觉模板与固定 UI 坐标主要基于 **`2560 × 1440` (16:9)** 标定（其他分辨率需按需微调或重新标定）。
> - **系统权限**：Windows 客户端（`StarRail.exe`）默认以管理员权限运行，操控脚本需在**管理员权限终端**下执行，且内置前台窗口锁（非游戏前台立即安全中止）。
> - **免责声明**：本项目仅供 AI Agent 自动化工程、计算机视觉感知与个人学习研究参考；请遵守游戏用户协议，自行评估与承担本地键鼠模拟带来的相关风险。

---

## 核心特性

1. **2–5 秒 B 站主视频攻略采集（`scripts/bili-guide.mjs`）**
   - 以 `BV19kcEz8E4r` 及其评论区为主证据源，按需查本地全量抽帧/口播 `D:\desk\star-video\map\` 与其他视频攻略；无需浏览器子代理、无需 `ffmpeg` / `yt-dlp`，通过官方 `480×270` 雪碧图 + 前 15 条热评（含嵌套回复）生成带时间戳的关键帧拼图。
2. **零冷启动 Python 实机控制与感知引擎（`scripts/nav_ctrl.py` + `scripts/observe.py`）**
   - Win32 硬件扫描码键鼠 + `SetProcessDPIAware()` + 精确前台窗口锁；支持 `turn_to:` 闭环转向、疾跑光流防卡墙、`walk_until_text:` / `click_text:` 本地 RapidOCR 刹车与点击、战斗 HUD 满大招判定及成就弹窗自动抓拍。
3. **通用助手 + 2D 冻结单步 + 专项状态机（`scripts/loop_runner.py` + `tools/` + `tasks/`）**
   - `tools/jump2d_step.py`：**实时 2D 跳跳乐转回合制**（`Esc` 解冻 → 毫秒按键 → 无遮挡抓帧叠网格 → 15ms 后重冻结），消除大模型思考延迟。
   - 11 个跨任务通用助手（攻略以图搜帧 `guide_lookup.py`、截图预处理/并排对比 `prep_view.py`、全图传送 `teleport.py`、3D 机巧鸟 `bird_pilot.py`、支援猎手 `support_hunter.py`、选人扫描 `pick_cells.py`、模拟宇宙跑房 `su_room_runner.py` 等）+ 21 个单成就/小游戏专项脚本。
4. **单成就卡片库 + 难度分级与实机验证 + SRE 自进化闭环**
   - `guides/` 采用 **「官方大类目录 + 一成就一 Markdown 卡片 + `L1–L4` 难度分级 + `verified` 实机验证态 + 关联脚本直链」** 结构，附 `guides/index.json` 与 `scripts/validate_guides.py --rebuild-index` 自动校验和索引重建。
   - `progress/` 默认 `.gitignore` 隔离个人账号数据；`AGENTS.md` 与 `docs/sre-principles.md` 内置「2-Strike 硬熔断、可观测性诊断与自我反思闭环」。

---

## 目录结构

```text
hsr-achievement-agent/
├── README.md                    # 项目总览与快速入口
├── SETUP.md                     # 新用户首次初始化 SOP（依赖/配置/成就同步/视角标定）
├── AGENTS.md                    # AI Agent 工作总约定（冷启动门禁、安全红线、自进化闭环）
├── CLAUDE.md                    # Claude Code 等工具入口指针
├── .python/                     # 工程内置 Python 3.13 运行时与全部依赖（已 gitignore）
├── python.cmd                   # 便捷入口：转发命令到 .python\python.exe
├── requirements.txt             # Python 依赖（numpy / opencv-python / Pillow / rapidocr-onnxruntime）
├── config.example.json          # 本机路径配置示例（本地复制为 config.local.json，已 gitignore）
├── assets/templates/            # 脚本依赖的静态视觉模板（4 个）
├── assets/references/           # 实机截图参照（如无名尘灵外观）
├── docs/                        # 长期工程规范与经验沉淀（7 份）
│   ├── architecture.md          # 四层架构与三阶段跑图提速演进
│   ├── workflow.md              # 选批 → 主视频+评论区核对 → 实机执行 → 验收同步 SOP
│   ├── control-manual.md        # Windows 操控手册与 2560×1440 坐标速查表
│   ├── subagent-executor-spec.md# 轻量执行子 Agent 分级预算与弹性收尾协议
│   ├── sre-principles.md        # SRE 运行准则（消除重复劳作 / 2-Strike 熔断 / 可观测性）
│   ├── lessons-learned.md       # 按主题分组的实机踩坑与经验库
│   └── 二相乐园-宝箱全收集路线清单.md # 51 分 P / 522 宝箱 / 13475 纪念币结构化底稿
├── guides/                      # 按官方成就大类分目录的无状态单成就卡片库（132 条卡片）
│   ├── README.md                # 官方大类总览、难度分布、验证状态与脚本直链（自动生成）
│   ├── index.json               # 机器可读全量索引（自动生成）
│   ├── 404-众秘探奇/             # <成就ID>.md 单卡片 + _overview.md 通用规划
│   ├── 405-与你同行的回忆/
│   ├── 407-战意奔涌/
│   ├── 408-瞬息欢愉/
│   └── 409-果壳中的宇宙/
├── scripts/                     # 感知、控键、采集、同步与专项自动化（42 个脚本）
│   ├── README.md                # 全量脚本清单与用法详解
│   ├── nav_ctrl.py / observe.py / loop_runner.py / hsr_ctrl.ps1 / calibrate.ps1
│   ├── config_loader.py / bili-guide.mjs / crop-storyboard.py / sync_achievements.mjs / validate_guides.py
│   ├── tools/                   # 11 个底层与跨任务通用助手（含 guide_lookup.py、prep_view.py）
│   └── tasks/                   # 21 个单成就/小游戏专项自动化脚本
├── templates/                   # 空白复用模板（guide-card / status / daily-plan / session-log / retrospectives）
├── progress/                    # 个人进度、跳过记录（skipped.md）与会话日志（默认 gitignore，仅提交 README.md）
└── cache/                       # 运行期截图与 B 站缓存（默认 gitignore）
```

---

## 快速上手（3 步）

> 完整交互式步骤、米游社网页导出方式与故障排查请直接阅读 **[SETUP.md](SETUP.md)**。

1. **安装依赖与初始化配置**（Windows 管理员终端，工程内置 Python 3.13 & Node.js 20+）：
   ```powershell
   .\.python\python.exe -m pip install -r requirements.txt
   Copy-Item config.example.json config.local.json   # 填入本机 StarRail.exe 路径
   ```
2. **准备攻略路线清单与进度文件**（不再要求个人未完成成就列表；如需同时查成就，再按需运行 `node scripts/sync_achievements.mjs`）：
   - 主路线清单：`docs/二相乐园-宝箱全收集路线清单.md`（主视频 `BV19kcEz8E4r`）
   - 本地进度与跳过记录：`progress/status.md`、`progress/skipped.md`（已 gitignore）
3. **预检与标定后交给 AI 启动**：
   ```powershell
   .\python.cmd scripts/nav_ctrl.py preflight
   .\scripts\calibrate.ps1
   ```
   日常接续直接发送：`请按 AGENTS.md 与 progress/status.md 严格按 BV19kcEz8E4r 视频顺序接续二相乐园全收集（单关 2 小时才跳过并写入 progress/skipped.md）。`

---

## 文档导航（按角色速查）

| 你是谁 / 想做什么 | 推荐直达文档 |
| --- | --- |
| 首次安装、同步个人成就并标定视角 | [SETUP.md](SETUP.md) |
| 查阅 132 条现成攻略、难度分级与实机验证状态 | [guides/README.md](guides/README.md) · [guides/index.json](guides/index.json) |
| 查阅全部自动化脚本与 CLI 参数 | [scripts/README.md](scripts/README.md) |
| 给 AI Agent 设定运行规范、红线与自进化闭环 | [AGENTS.md](AGENTS.md) · [docs/sre-principles.md](docs/sre-principles.md) |
| 了解系统分层、SOP、子 Agent 协议、坐标与踩坑 | [docs/architecture.md](docs/architecture.md) · [docs/workflow.md](docs/workflow.md) · [docs/control-manual.md](docs/control-manual.md) · [docs/lessons-learned.md](docs/lessons-learned.md) |
