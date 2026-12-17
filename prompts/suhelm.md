# `SuHelm` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Antigravity
- **项目来源**：`https://github.com/suyi-92/SuHelm`
- **最后更新**：2026-12-17

---

请帮我安装多 Agent 编排技能 `SuHelm`（用于在 Antigravity 主对话中调度本机 Codex CLI / Codex Desktop 后台协作）。全程不要强制关闭或重启当前客户端，并保留我原有的其他技能、配置与聊天记录：

## 一、前置环境与已有安装检测

1. 检查本机前置依赖：
   - Node.js（需 `>= 20`）与 Git；
   - 是否已安装并登录官方 OpenAI Codex CLI 或 Codex Desktop（如检查 `codex --version` 或确认本地 Codex 可用）。
2. 检查目标目录 `~/.gemini/config/skills/SuHelm`（Windows 为 `%USERPROFILE%\.gemini\config\skills\SuHelm`）是否已存在：
   - 若已存在且为 `suyi-92/SuHelm` 的干净 Git 仓库，先检查是否有本地未提交修改；确认无本地修改并征得我同意后执行 `git pull --ff-only` 更新。
   - 若存在本地修改或非同源目录，先展示差异并交由我决定如何处理，禁止静默覆盖或删除。
3. 若同时检测到 `~/.agents/skills/SuHelm` 存在同名目录，先比对两者内容并告知 Antigravity App/CLI 优先加载 `~/.gemini/config/skills/`，由我决定是否去重。

## 二、安装或更新 SuHelm（零依赖，无需 `npm install`）

- 若为全新安装，将官方仓库克隆到全局技能目录（若直连超时，仅在当前 git 命令临时走本机代理）：
  - Windows（PowerShell）：
    ```powershell
    git clone https://github.com/suyi-92/SuHelm.git "$HOME\.gemini\config\skills\SuHelm"
    ```
  - macOS / Linux：
    ```bash
    git clone https://github.com/suyi-92/SuHelm.git ~/.gemini/config/skills/SuHelm
    ```
- 若为已有干净克隆，在目标目录执行 `git pull --ff-only`。

## 三、可选单机默认配置（按需）

- `SuHelm` 默认开箱即用，完整沿用本机 `~/.codex/config.toml` 配置，默认走官方 `codex-app-server` 驱动，**无需强制修改任何配置**。
- 仅当我明确提出要固定默认驱动、Codex 二进制来源或各模式推理强度时，再通过 `suhelm.mjs config init` / `config set` 写入 `~/.suhelm/config.json`（不改动技能仓库内文件；若 `~/.suhelm/config.json` 已存在，写入前先比对差异并征得我同意）。

## 四、环境体检与收尾指引

1. 运行 `doctor` 体检校验 Node.js、Git 与本机 Codex 环境：
   - Windows（PowerShell）：
     ```powershell
     node "$HOME\.gemini\config\skills\SuHelm\scripts\suhelm.mjs" doctor
     ```
   - macOS / Linux：
     ```bash
     node ~/.gemini/config/skills/SuHelm/scripts/suhelm.mjs doctor
     ```
   核对输出包含 `"ok": true` 且成功探测到本机 Codex 二进制路径与版本；若探测异常，如实报告缺失项与修复建议。
2. （可选）可追加一次 `--dry-run` 验证参数与提示词解析流程（不启动模型）：
   - Windows（PowerShell）：`node "$HOME\.gemini\config\skills\SuHelm\scripts\suhelm.mjs" run --dry-run --mode audit --prompt "检查环境"`
   - macOS / Linux：`node ~/.gemini/config/skills/SuHelm/scripts/suhelm.mjs run --dry-run --mode audit --prompt "检查环境"`
3. 向我汇总安装路径、当前 Git 提交版本、`doctor` 探测到的 Codex 来源/版本与校验结果，并提醒：
   - 确认 Antigravity 已识别 `SuHelm` 技能（如未立即刷新，开启新会话或重启客户端）；
   - 日常可直接在对话中说「把这个模块重构交给 Codex 做」或「让 Codex 只读审计这批改动」触发；如需在终端旁路实时查看进度，可运行：
     - Windows（PowerShell）：`node "$HOME\.gemini\config\skills\SuHelm\scripts\watch.mjs" --bell`
     - macOS / Linux：`node ~/.gemini/config/skills/SuHelm/scripts/watch.mjs --bell`
