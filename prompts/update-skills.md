# 全局 Skills 自动扫描与更新提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex / Antigravity / Claude Code 等
- **核心来源**：`https://github.com/suyi-92/SuPrompt` 及已核实的独立 Git 仓库
- **最后更新**：2026-12-23

---

请自动查找全局已安装的 Skills，比对可用更新，先展示盘点表和实质差异，经我明确确认后再更新选定目录。保留账号、聊天记录、配置及其他插件和技能，不强制关闭或重启客户端。

## 一、只读扫描

按当前用户的主目录展开路径。PowerShell 用 `Join-Path $HOME '.agents/skills'`，CMD 用 `"%USERPROFILE%\.agents\skills"`，POSIX Shell 用 `"$HOME/.agents/skills"`。向原生程序或 .NET API 传入展开后的路径，勿传字面量 `~` 或 `%USERPROFILE%`。

检查下列目录，缺失即跳过，不创建。按实际路径识别同一目录的别名，跳过 `.system` 等系统内置目录及其链接，不改动无关第三方技能。

- `~/.agents/skills`、`~/.agent/skills`、`~/.codex/skills`
- `~/.gemini/config/skills`、`~/.gemini/skills`、`~/.gemini/antigravity-cli/skills`、`~/.gemini/antigravity/skills`
- `~/.claude/skills`、`~/.cursor/skills`、`~/.windsurf/skills` 及客户端已配置的其他全局技能目录

## 二、识别来源并准备候选

### A 类 · SuPrompt 自托管技能

1. 将 `https://github.com/suyi-92/SuPrompt` 的 `main` 浅克隆到目标外临时区，记录提交 SHA。直连超时可用本机代理。动态对照该版本 `skills/` 下的目录、`SKILL.md` 的 `name` 及相应安装提示词的文件白名单。只处理已安装项，来源存疑的同名技能先保留并请我确认。
2. 当前自托管技能均含 `SKILL.md` 与 `agents/openai.yaml`，其中 `single-window-dev` 另含 `references/task-records.md`，`paper-figures` 另含 `references/palettes-and-3d.md` 及 `scripts/plot_style.py`、`scripts/chart_recipes.py`、`scripts/verify_plot.py`。按同一 SHA 在临时区收齐每项白名单文件，不复制克隆的 `.git` 与 `__pycache__`。
3. **逐副本保留署名**。从本地 `su-git-commit-push/SKILL.md` 提交格式代码块的 `【<本地署名>】<本次提交主题概括>` 行提取署名。若与默认 `【苏忆】` 不同，先在该副本的临时候选模板中仅对前缀做一次字面量替换，保留原署名。模板缺失、匹配不唯一或署名为空、含嵌套方括号或控制字符时，暂停该项请我确认，禁止回退覆盖。
4. 确认文件齐全、非空、UTF-8 无 BOM、LF 换行。解析 YAML 和 frontmatter，核对技能名、最终署名及内部相对引用。校验通过后再逐文件比较**最终候选**与本地内容。若已有 `.git` 或额外自定义文件，保留原件并列出差异，由我决定原地仅更新白名单文件或另行清理迁移。

### B 类 · 独立 Git 仓库

1. 对 `SuHelm`（`https://github.com/suyi-92/SuHelm`）及我指定纳入的其他独立仓库，确认技能目录本身就是仓库根。只读检查 `git remote -v`、当前分支与上游、`git --no-optional-locks status --porcelain --untracked-files=all`，不回显凭据。A 类目录带有 `.git` 时仍按 A 类处理。
2. 核实来源后用 `git ls-remote` 查询上游分支最新 SHA，比较双方历史、提交和文件差异。缺少对象时在外部临时克隆中检查，不在安装目录提前 fetch。有本地修改、本地领先、分叉、来源不符或无法核实时保留原样并说明。工作区干净且版本相同则跳过，仅在可快进时提供 `git pull --ff-only` 方案。

### C 类 · 多目录重复

对 A、B 类同时检查同名副本，如 `~/.agents/skills/` 与 `~/.gemini/config/skills/` 或 `~/.codex/skills/` 下的同一技能。列出各自路径、彼此差异及客户端加载优先级，提示可能遮蔽新版的副本。以实际发现结果为准，无法确认则标明未知。由我选择同步更新全部、仅更新指定目录或单独确认后清理重复副本，绝不擅自删除。

## 三、展示差异并等待确认

每个目录一行，状态可并列。附上脱敏的实质差异及影响，区分上游变化和能确认的本地修改。完全一致的自动跳过。更新前请我确认具体目录与操作，清理、迁移或卸载须另列归属、保留内容和影响并单独确认。

| 技能名 | 目录路径 | 来源类型 | 状态 | 加载优先级 | 差异与拟操作 |
| --- | --- | --- | --- | --- | --- |
| 技能 | 实际路径 | A / B，重复加标 C | 已是最新 / 可更新 / 本地有改动 / 含既有 `.git` / 多目录重复 | 已核实或未知 | 变更摘要及范围 |

## 四、按目录更新与验证

1. 写前复核本地内容、来源和已确认版本。发生变化则重新比对并确认，未获授权的目录保持原样。
2. **A 类**按目录整套原子切换。先在同一文件系统的目标外备齐最终版本，保留既有非白名单内容，无法安全切换或回滚时不写入。落盘后与候选逐项核对，复查署名与引用，失败恢复原安装。不得引入新的 `.git` 或临时文件。
3. **B 类**仅在复查工作区干净、上游分支仍指向已确认 SHA 且本地 HEAD 是目标提交的祖先后，先 `git fetch <remote> refs/heads/<branch>:refs/remotes/<remote>/<branch>`，核对 `git rev-parse refs/remotes/<remote>/<branch>` 精确等于 `<已确认的完整SHA>`，再执行 `git merge --ff-only <已确认的完整SHA>`（避免部分远端拒绝裸 SHA 拉取并保持远端跟踪分支同步）。核对 HEAD 等于目标 SHA 且工作区仍干净，失败时停止该项并报告实际状态，不强制重置。`SuHelm` 可按需在其仓库根运行 `node scripts/suhelm.mjs doctor` 体检。
4. 最后只清理本次临时区。按目录汇总**已更新 / 已跳过 / 保留本地未动**、版本、验证结果与失败原因。单列客户端是否已发现更新，可提示新开会话、在支持的 CLI 中执行 `/skills reload` 或自行重启客户端。
