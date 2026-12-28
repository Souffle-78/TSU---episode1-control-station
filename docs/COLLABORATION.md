# 双电脑协作规范（Mac Harness + Windows Harness）

**仓库**：`Souffle-78/TSU---episode1-control-station`
**稳定分支**：`main`
**当前版本**：v1.0.9（2026-12-28 离线验证）
**原则**：一套共享源码，两条平台构建线；Mac 管共享软件与发布，Windows 管 Windows 构建与离线验证；所有变更走分支/PR，不靠聊天传话。

---

## 1. 角色与所有权

### macOS Harness（主开发/发布）

负责：

- `app/episode1_app/**`、`app/main.py`、`app/requirements.txt`、`app/assets/**`
- `app/build_macos.sh`、`.github/workflows/build-macos.yml`
- `arm/**`、`kinematics/**`、导师报告、根 README
- Mac 本机构建、真机小角度测试、GitHub Release/tag/资产校验
- 共享代码的最终代码审查

不负责/不修改：

- `app/build_windows.ps1`
- `.github/workflows/build-windows.yml`
- `app/windows/**`（如后续创建）
- Windows 离线验证报告正文

### Windows Harness（Windows 平台负责人）

负责：

- `app/build_windows.ps1`
- `.github/workflows/build-windows.yml`
- `app/windows/**`（如新增 Windows 专属代码/资源）
- `docs/validation/windows/**`
- Windows 构建、离线启动、UI/三语/主题/DEMO/FK/IK/端口过滤测试
- Windows 专属问题的定位和修复

默认只读（需要改时开 `[windows][shared]` PR，由 macOS 审核）：

- `app/episode1_app/**`、`app/main.py`、`app/assets/**`
- `arm/**`、`kinematics/**`
- 根 README/报告/发布配置

**边界判断**：能用 `app/windows/**`、构建脚本、CI 或 Windows 专属条件解决的，Windows 直接自主完成；必须改共享运行时的，开共享 PR，不要直接 push main，也不要自己改版本号/发 Release。

---

## 2. 仓库和分支

- `main` 永远可构建、可发版；禁止任何一方直接 push。
- 每项任务从最新 `main` 开分支：

  | 类型 | 命名 | 例子 |
  |---|---|---|
  | Windows 任务 | `win/<issue>-<topic>` | `win/32-port-filter` |
  | Mac 任务 | `mac/<issue>-<topic>` | `mac/33-ik-precision` |
  | 文档/公共规则 | `docs/<topic>` | `docs/collaboration` |
  | 共享代码修复（Windows 发起） | `win/<issue>-shared-<topic>` | `win/34-shared-log-i18n` |

- 一任务一 PR；不要顺手重构、不要混入无关文件。
- 不 force-push 已公开分支；不复用已合并分支；不把大文件/构建产物提交进 Git（Release 资产除外）。
- 合并前必须 rebase/merge 最新 `main`，解决冲突后再跑测试。
- 合并方式：squash merge。

### 合并权限（简化版）

1. **Windows-only PR**（只改 Windows-owned 文件 + `docs/validation/windows/**`）：Windows CI 通过、Windows 负责人自测通过，可自行 squash merge。
2. **共享代码/arm/kinematics/报告 PR**：必须 macOS 审核并合并。
3. **Mac-only PR**：macOS 合并。
4. **版本号、tag、Release**：只有 macOS 操作。

如果不确定是否属于 shared，按 shared 处理，先问/开 Issue，不猜。

---

## 3. 统一开发口径

### 3.1 软件结构

- 共享运行时代码在 `app/episode1_app/`，两端必须运行同一份。
- 平台差异只能放在：
  - `app/build_macos.sh` / `app/build_windows.ps1`
  - `.github/workflows/build-*`
  - Windows 专属的 `app/windows/`（如果确有必要）
- 不允许维护“Mac 版 `episode1_app`”和“Windows 版 `episode1_app`”两份拷贝。所有平台通用 bug 在共享代码修一次，两边 CI 都验证。
- `app/requirements.txt` 是依赖唯一来源；本地虚拟环境不提交。
- PyInstaller 固定 `6.22.3`；Python 目标 `3.11`；不要无故升级。
- 新增依赖必须说明用途、许可证、两端打包影响，并更新 `requirements.txt`/hooks/build 脚本（对应 owner）。

### 3.2 版本与发布

- 当前版本字符串在 `app/episode1_app/i18n.py` 的三语状态栏；**只有 macOS 发布 PR 修改**，Windows 不要在 PR 里改。
- 版本格式 `MAJOR.MINOR.PATCH`；tag `v1.0.9`；Release 标题使用同一版本号。
- 产物命名固定：
  - `Episode1-macOS-arm64.zip`
  - `Episode1-Windows-x64.zip`
- 发布流程：
  1. 相关 PR 合并到 `main`，CI/离线验收通过；
  2. macOS 创建 tag/Release，上传 Mac zip 和 Windows zip；
  3. Release notes 写明 commit SHA、两个 zip 的 SHA256、已验证/未验证范围；
  4. Windows 从 Release 下载 Windows zip，核对 SHA256，更新 `docs/validation/windows/`。
- Windows 可触发 GitHub Actions 构建、下载 artifact、验证，但不直接创建/修改 Release 资产（由 macOS 统一发布，避免两个发布源）。
- Release 资产永远对应同一个 commit SHA；不要在旧版本上追加新文件。

### 3.3 动力学/运动学契约

这些是两端共享的“物理口径”，没有新实测证据不允许改：

- FK 主实现：`kinematics/episode1_poe.py`（指数积 PoE）；
- DH：`kinematics/episode1_model.py`（来源、对照、雅可比、当前 DLS IK）；
- 关节映射：`q = [J1, 90 + J2, -J3, J4, -J5, J6]`（度）；
- 方向：**J2+ 逆时针/向上；J3+ 顺时针/向下**；J2+ 对应 `q2=90+J2`，J3 对应 `q3=-J3`；
- 当前已验证：P0 home `(302,0,422)`；P2 `q=[0,90,-10,0,0,0]` → FK `(307.97,0,378.26)`；P3 `q=[0,85.113,-5.007,0,0,0]` → FK `(325,0,378)`，实测 `(325,0,374)`；
- P1/J2 历史数据已废弃（J2 符号修正前测得），不要用于新验证；
- J1 软限位 `-180…+160`，但 J1 正方向间歇卡阻尚未修复：**禁止自动正向 J1 运动**；真机测试 J1 固定 0°；
- 供电 12–32 V，严禁 48 V；CAN 只接 CAN_H/CAN_L，不接 GND；不刷固件；驱动器写 X42S_V1.0/V1.0.2，不写 Emm42 V5。

几何/DH/符号改动必须单独 PR，附新测量数据、误差计算、影响范围，由 macOS 审核。

### 3.4 安全红线

- 不刷固件、不改驱动器内部参数（除非有明确手册步骤和书面确认）；
- 不在 J1 正向自动运动；
- 真机前先 `info`/`state`，确认电压、软限位、当前角度；手放在电源开关上；
- 小角度、低速、逐步，一次只测一个关节；
- 任何“在线/6 轴/电压/电流/温度”必须来自真实硬件；DEMO 必须标注 DEMO；
- 不把模拟 CAN/COM 结果写成真实硬件验收。

---

## 4. 测试与验收矩阵

### Windows（离线，当前无机械臂/UTC-T01）

每个 Windows PR 至少：

1. `cd app && .\build_windows.ps1` 成功；
2. 解压后启动 `Episode1.exe`，窗口正常、无崩溃；
3. 版本号正确；
4. 中/英/俄三语切换、浅/深主题切换；
5. DEMO 连接、6 轴状态显示、单轴/同步演示；
6. FK home = `(302,0,422)`；P3 = `(325,0,378)`（注意当前 UI 只显示 1 位小数，精确问题属于 macOS 共享代码待修）；
7. IK 演示；
8. 无适配器时端口列表不出现蓝牙 COM，默认 `DEMO`（当前 v1.0.9 为已知失败项）；
9. 日志/配置离线状态（当前已知项见下）。

### macOS

1. `py_compile app/main.py app/episode1_app/*.py`；
2. `python -m unittest discover -s kinematics/tests -v`（应 14 项通过）；
3. `arm/tests` 相关离线测试（按改动）；
4. 构建 `.app`，截图冒烟，核对版本/三语/主题；
5. 真机测试只在实验室做，记录电压、J1=0、姿态、结果；J1 正向不自动测。

### 验收报告最小字段

- 日期/时区、机器平台（macOS 版本/Windows 版本、架构）；
- Git commit SHA、产物文件名、字节数、SHA256；
- 环境（是否有适配器/机械臂/电源）；
- 测试项逐条 PASS/FAIL/未验证；
- 截图/日志证据路径；
- 结论：通过 / 部分通过 / 不通过；
- 已知问题列表（分级）和下一步。

---

## 5. 报告与证据

- Mac 记录：`docs/validation/mac/`
- Windows 记录：`docs/validation/windows/<YYYY-MM-DD>-v<版本>-offline.md`
- Windows 报告示例：`docs/validation/windows/2026-12-28-v1.0.9-offline.md`
- 报告中必须明确“无机械臂，仅 DEMO 离线验证”，不得把 `COM3` 等蓝牙串口当适配器。
- 截图可放 `docs/validation/windows/assets/`（只放必要图，不提交巨型原始视频）。
- 不在仓库放密码、Token、SSH key、个人隐私数据。

---

## 6. 沟通与任务流转

### 每次任务用 GitHub Issue/PR 描述，不要靠聊天传话

Issue/PR 模板字段：

```text
任务：
负责人：Mac / Windows
平台范围：
允许修改文件：
不改什么：
验收标准：
测试命令/结果：
硬件是否在场：
产物/报告路径：
```

### 交接包（必须）

每次 Windows 结束任务，只给这 6 项：

1. 分支名；
2. commit SHA；
3. 版本号；
4. 修改文件列表；
5. 通过/失败/未验证的测试；
6. Windows zip SHA256 + 验证报告路径。

Mac 同理回传：合并 commit、tag、Release URL、Mac zip SHA256。

### 不做什么

- 不要在没有 Issue/PR 的情况下直接让另一方“顺便改一下”；
- 不要把一整段聊天记录当规格；规格写进 Issue/PR；
- 不要双方同时改同一共享文件；先开 PR 或认领 Issue；
- 不要在 `main` 上直接提交。

---

## 7. 当前 Windows v1.0.9 离线报告待处理项与归属

| 项 | 级别 | 归属 | 状态/下一步 |
|---|---|---|---|
| 无适配器时列出蓝牙 COM 并默认 COM3 | 高 | Windows | 端口枚举在共享运行时；若必须改共享代码，开 `[windows][shared]` PR；先确认 Windows-only 方案是否可行 |
| FK/IK 显示 1 位小数，P3 精确验证不完整 | 中 | Mac | 共享 UI 改精度（至少 3 位小数），重跑 P3 |
| IK 把目标栏改成达成位姿 | 中 | Mac | 保留原始目标，另显示达成位姿 |
| 未连接配置页显示 DEMO 数据 | 低 | Mac | 未连接显示空/无数据 |
| EN/RU 日志正文中文 | 低 | Mac | i18n 日志键 |
| EXE 未签名 | 提示 | Windows/发布 | 开发版接受；对外分发再处理 |

> 注意：端口枚举逻辑在共享 `backend.py`/`window.py`；因此由 Windows 提供复现/建议，若要改共享代码走 `[windows][shared]` PR，由 macOS 审核；Windows 负责 Windows 实机离线回归。

---

## 8. 快速命令

### Mac

```bash
cd /Users/zhanghanjie/robot-2026
# 或在 clone 中
git fetch origin && git switch main && git pull --ff-only
git switch -c mac/<issue>-<topic>

/Applications/FreeCAD.app/Contents/Resources/bin/python -m unittest discover -s kinematics/tests -v
cd app && PYTHON=/tmp/e1build/bin/python ./build_macos.sh
```

### Windows

```powershell
git clone https://github.com/Souffle-78/TSU---episode1-control-station.git
cd TSU---episode1-control-station
git fetch origin
git switch main
git pull --ff-only
git switch -c win/<issue>-<topic>
cd app
.\build_windows.ps1
```

### 共同检查

```bash
git status --short
git diff --stat
git log -1 --oneline
```
