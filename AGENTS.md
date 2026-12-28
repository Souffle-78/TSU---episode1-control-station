# AGENTS.md — Episode 1 双平台协作规则

本仓库由两台电脑上的 Harness 共同开发：**macOS 端负责共享软件、机械臂/运动学与发布；Windows 端负责 Windows 构建、CI 和 Windows 离线验证**。所有协作者开始工作前必须读本文件和 `docs/COLLABORATION.md`。

## 一句话目标

一个仓库、一个 `main`、一套共享代码、两条平台构建线。不要各自维护一份“自己的版本”。

## 所有权（硬边界）

| 范围 | 所有者 | 规则 |
|---|---|---|
| `app/episode1_app/**`、`app/main.py`、`app/requirements.txt`、`app/assets/**` | macOS | 共享运行时代码；Windows 默认只读，发现 Windows 专属问题走 PR |
| `app/build_macos.sh`、`.github/workflows/build-macos.yml` | macOS | Windows 不修改 |
| `app/build_windows.ps1`、`.github/workflows/build-windows.yml`、`app/windows/**` | Windows | macOS 不修改 |
| `kinematics/**`、`arm/**` | macOS | 几何/控制契约；Windows 只读，改前必须单独 PR 并经 macOS 审核 |
| `docs/validation/mac/**` | macOS | Mac 本地/真机验证记录 |
| `docs/validation/windows/**` | Windows | Windows 离线验证记录 |
| 根 `README*`、`kinematics/docs/advisor_report_*`、Release | macOS | Windows 提建议，不直接改发布内容 |
| `AGENTS.md`、`docs/COLLABORATION.md`、PR/Issue 模板 | 共同 | 变更需两台电脑都同意 |

**默认原则：不要修改别人拥有的文件。** 必须在共享文件里修 Windows bug 时，单独开一个 `[windows][shared]` PR，说明为什么不能放在 Windows-only 文件里，由 macOS 审核。反之，macOS 不得改 Windows 构建脚本/工作流。

## 分支和合并

- `main` 是唯一稳定分支；**任何人不得直接 push 到 `main`**。
- 分支命名：`win/<issue号>-<短描述>`、`mac/<issue号>-<短描述>`、`docs/<短描述>`。
- 一个任务一个分支、一个 PR；不要顺便重构、不要混入无关文件。
- Windows 专属文件 + CI 全绿的 PR，Windows 所有者可以合并；涉及共享代码、`arm/**`、`kinematics/**`、发布内容的 PR，必须由 macOS 审核合并。
- 合并用 squash；不要 force-push 已公开的分支；不要复用旧分支。
- 每次开始任务前 `git fetch origin && git switch main && git pull --ff-only`，再创建新分支。

## 共享契约（不可随意改）

- FK 主实现：`kinematics/episode1_poe.py`（PoE）；`kinematics/episode1_model.py`（DH 对照、雅可比、DLS IK）保留。
- 关节角映射：`q = [J1, 90 + J2, -J3, J4, -J5, J6]`（度）。
- 方向约定：**J2+ 为逆时针/向上；J3+ 为顺时针/向下**。这是 P3 实测确认的软件口径。
- 已验证姿态：P0 home `(302, 0, 422)`；P2 `q=[0,90,-10,0,0,0]` → `(307.97, 0, 378.26)`；P3 `q=[0,85.113,-5.007,0,0,0]` → `(325, 0, 378)`；测量值 P3 `(325,0,374)`。
- 当前 J1 软限位 `-180…+160`；**J1 正方向有间歇卡阻，未修复前禁止自动正向运动**。
- 不刷固件；不把驱动器写成 Emm42 V5；供电 12–32 V，严禁 48 V；CAN 不接 GND。
- Python 依赖版本以 `app/requirements.txt` 为准；不要无故升级 PySide6/PyInstaller。
- 版本号目前在 `app/episode1_app/i18n.py` 的三语状态栏字符串里；**只有 macOS 发布 PR 改版本号并打 tag**，Windows 不改版本号。
- 产物命名固定：`Episode1-macOS-arm64.zip`、`Episode1-Windows-x64.zip`；Release 由 macOS 创建，Windows 提供 CI 构建和验证结果。

## 工作流（Windows 端）

1. 读 `AGENTS.md`、`docs/COLLABORATION.md`、`README.md`、最新 `docs/validation/windows/*.md`。
2. 从 `main` 建 `win/<issue>-<topic>`。
3. 只改自己拥有的文件；需要共享改动时先开 Issue/PR 说明。
4. 本地跑：
   ```powershell
   cd app
   .\build_windows.ps1
   ```
   再按 PR 模板记录 EXE 启动、版本、三语、主题、DEMO、FK/IK、端口过滤结果。
5. 写报告到 `docs/validation/windows/<日期>-v<版本>-offline.md`；必须包含 commit SHA、产物 SHA256、环境、通过/失败/未验证项。
6. push 分支，开 PR，按模板填结果；CI 通过后按上面的合并权限合并。

## 工作流（macOS 端）

1. 从最新 `main` 建 `mac/<issue>-<topic>`。
2. 改共享代码后至少跑：
   ```bash
   /Applications/FreeCAD.app/Contents/Resources/bin/python -m py_compile app/main.py app/episode1_app/*.py
   /Applications/FreeCAD.app/Contents/Resources/bin/python -m unittest discover -s kinematics/tests -v
   ```
   并构建/启动 Mac 版做截图冒烟测试。
3. 不在 macOS 修改 Windows 构建/工作流；需要时在 PR 里 @Windows owner 或开 Issue。
4. 合并到 `main` 后由 macOS 创建 Release/tag，上传两个平台的 zip 和 SHA256；Windows 验证 Windows 资产。

## 真机/离线边界

- **Windows 电脑当前没有机械臂/UTC-T01**：只允许离线验证，必须写“DEMO”，不得把模拟数据写成真实 CAN。
- Mac 端可以做真机小角度测试；J1 固定 0°，手放在电源开关上，低速，先 `info`/`state` 再动作。
- 任何硬件验收记录必须写明：机械臂是否在场、是否上电、真实 COM、电压、软限位、测试姿态、结果和限制。
- 不在 Issue/PR/仓库里写密码、PAT、SSH 私钥、API key。

## 沟通规则（避免反复传话）

- 任务规格放 GitHub Issue；结果放 PR；讨论放 PR 评论；不要依赖聊天记录作为唯一来源。
- 每个 PR/Issue 必须写：目标、允许修改的文件、验收标准、测试/证据、明确不做什么、硬件是否在场。
- 交接时只传“分支 + commit SHA + 产物 SHA256 + 验证报告路径”，不要贴整段对话。
- 不确定的结论写“未验证”，不要猜；改 DH/几何/关节符号前必须有新测量证据并单独 PR。

## 当前已知问题（Windows 离线报告摘录）

- 无适配器时端口列表出现蓝牙 `COM3/COM4` 并默认选 `COM3` — Windows 优先修；
- FK/IK 角度只显示 1 位小数，P3 精确角度未验证 — macOS 修共享 UI；
- IK 后目标栏被改成达成位姿 — macOS 修共享 UI；
- 未连接配置页显示 DEMO 模拟值 — macOS 修；
- 英文/俄文日志正文仍为中文 — macOS 修；
- EXE 未 Authenticode 签名 — 开发版接受，正式分发前再处理。

任务归属、边界和验收以 `docs/COLLABORATION.md` 为准。
