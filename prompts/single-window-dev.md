# `single-window-dev` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex
- **技能来源**：`https://github.com/suyi-92/SuPrompt`（`skills/single-window-dev/`）
- **最后更新**：2026-12-17

---

请帮我安装 `single-window-dev`。保留原有账号、聊天记录、配置及其他插件和技能，不强制关闭或重启客户端。安装本身不启动协作或建账。

## 一、只读盘点

1. 默认目标为 `~/.agents/skills/single-window-dev`。PowerShell 用 `Join-Path $HOME '.agents/skills/single-window-dev'`，CMD 用 `"%USERPROFILE%\.agents\skills\single-window-dev"`，POSIX Shell 用 `"$HOME/.agents/skills/single-window-dev"`。向原生程序或 .NET API 传入展开后的路径，勿传字面量 `~` 或 `%USERPROFILE%`。
2. 检查目标和 `~/.codex/skills/single-window-dev`。若存在同名副本，先比对内容，说明差异、实际加载来源及保留、同步或去重选项。保留原件，清理或卸载前另列归属与影响并征得我明确同意。

## 二、收齐并验证候选

1. 在目标目录外的临时区按相对路径收齐以下三个白名单文件。可通过 `git ls-remote https://github.com/suyi-92/SuPrompt.git refs/heads/main` 解析提交 SHA 后将三个 Raw 地址中的 `main` 换成同一 SHA（避免触发 GitHub API 匿名限流），或从同仓库一次 `--depth 1` 浅克隆中取齐三份文件（直连超时可用本机代理），勿混用版本。
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/single-window-dev/SKILL.md`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/single-window-dev/agents/openai.yaml`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/single-window-dev/references/task-records.md`
2. 确认三文件非空、UTF-8 无 BOM、LF 换行。解析 `SKILL.md` 的 YAML frontmatter 和 `agents/openai.yaml`，核对 `name: single-window-dev`、描述与界面配置。确认正文相对链接 `references/task-records.md` 指向此次收齐的模板。缺失或校验失败即停，保留原安装。

## 三、比对与安装

1. 逐文件比对完整候选与本地版本，完全一致则跳过写入。列出目标、实质差异、本地修改及影响，得到我明确同意后才安装或更新。若已有 `.git` 或额外文件，先保留并报告，由我决定仅更新白名单或迁移。
2. 写前复核目标未变。保留非白名单内容，在同一文件系统上整套原子切换，禁止逐个下载覆盖。无法安全切换或回滚时先停。不得引入新的 `.git` 或临时文件。落盘后逐项与候选核对并复查相对引用，失败恢复原安装，最后只清理本次临时区。

## 四、验证与启用

- 分别报告**已写入**（目标、版本、三份文件与校验结果，未写则说明）和**客户端已发现**（Codex 技能列表及加载路径）。未能确认发现时标为待验证，可提示新开会话或自行重启 Codex。
- 输入 `$single-window-dev` 或明确要求单窗口协作即可启用。确认任务目标与实施、验证、本地提交、推送四项授权后按范围行动。仓库要求单独确认提交时须有明确提交授权，推送须另行指示。
