# `paper-figures` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex / Antigravity / Claude Code 等
- **技能来源**：`https://github.com/suyi-92/SuPrompt`（`skills/paper-figures/`）
- **最后更新**：2026-12-23

---

请帮我安装 `paper-figures`。保留原有账号、聊天记录、配置及其他插件和技能，不强制关闭或重启客户端。安装过程不修改任何论文目录，也不擅自安装 Python 第三方包。

## 一、只读盘点

1. 默认安装到 `~/.agents/skills/paper-figures`（适用 Codex、Antigravity App/CLI、Claude Code 等；独立 IDE 按其对应全局技能目录处理）。PowerShell 用 `Join-Path $HOME '.agents/skills/paper-figures'`，CMD 用 `"%USERPROFILE%\.agents\skills\paper-figures"`，POSIX Shell 用 `"$HOME/.agents/skills/paper-figures"`。向原生程序或 .NET API 传入展开后的路径，勿传字面量 `~` 或 `%USERPROFILE%`。
2. 只读检查目标路径、当前工作区各级技能目录、`~/.codex/skills/`、`~/.gemini/config/skills/`、`~/.gemini/skills/`、`~/.gemini/antigravity-cli/skills/`、`~/.gemini/antigravity/skills/` 与 `~/.claude/skills/`。若发现同名副本，先比对内容并标明加载顺序、差异及保留、同步或去重选项；清理或卸载前另列归属与影响并征得我明确同意。

## 二、收齐并验证候选

1. 在目标目录外的临时区按相对路径收齐以下 6 个白名单文件。可通过 `git ls-remote https://github.com/suyi-92/SuPrompt.git refs/heads/main` 解析提交 SHA 后将 6 个 Raw 地址中的 `main` 换成同一 SHA（避免触发 GitHub API 匿名限流），或从同仓库一次 `--depth 1` 浅克隆中取齐全部文件（直连超时可用本机代理），勿混用版本。
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/paper-figures/SKILL.md`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/paper-figures/agents/openai.yaml`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/paper-figures/references/palettes-and-3d.md`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/paper-figures/scripts/plot_style.py`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/paper-figures/scripts/chart_recipes.py`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/paper-figures/scripts/verify_plot.py`
2. 确认 6 个文件非空、UTF-8 无 BOM、LF 换行。解析 `SKILL.md` 的 YAML frontmatter 与 `agents/openai.yaml`，核对 `name: paper-figures`、描述及界面配置；核对 `SKILL.md` 中全部相对链接（`scripts/plot_style.py`、`scripts/chart_recipes.py`、`scripts/verify_plot.py`、`references/palettes-and-3d.md`）均指向此次收齐的文件。若本机已安装 Python，用 `python -B -m py_compile`（或 `python3 -B -m py_compile`）仅在临时区校验 3 个 `.py` 语法无误（不生成 `__pycache__`）。缺失或校验失败即停，保留原安装。

## 三、比对与安装

1. 逐文件比对完整候选与本地版本，完全一致则跳过写入。列出目标路径、实质差异、本地修改及影响，得到我明确同意后才安装或更新。若已有 `.git` 或额外自定义文件，先保留并报告，由我决定仅更新白名单或另行迁移。
2. 写前复核目标未变。保留非白名单内容，在同一文件系统上整套原子切换，禁止逐个下载覆盖。无法安全切换或回滚时先停。不得引入新的 `.git`、`__pycache__` 或临时文件。落盘后逐项与候选核对并复查相对引用，失败恢复原安装，最后只清理本次临时区。

## 四、验证与使用

- 分别报告**已写入**（目标路径、提交版本、6 份文件与校验结果，未写则说明）和**客户端已发现**（客户端技能列表及加载路径）。未能确认发现时标为待验证，可提示新开会话、在支持的 CLI 中执行 `/skills reload` 或自行重启客户端。
- 顺带只读检查本机 Python 运行依赖是否就绪（`matplotlib >= 3.8`、`numpy`、`Pillow`、`PyMuPDF` 及可选 `pdftoppm`），若缺失仅列出安装建议，不自动安装。
- Codex 可用 `$paper-figures` 触发，Antigravity 与其他客户端在绘图或重构论文插图时可直接按需求或技能名调用；使用时先确认目标期刊方案（A IEEE/JCP、B Nature、C ACM TOG）与印刷栏宽。
