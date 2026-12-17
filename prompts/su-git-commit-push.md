# `su-git-commit-push` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex / Antigravity
- **技能来源**：`https://github.com/suyi-92/SuPrompt`（`skills/su-git-commit-push/`）
- **最后更新**：2026-12-17

---

请帮我安装 `su-git-commit-push`。保留原有账号、聊天记录、配置及其他插件和技能，不强制关闭或重启客户端。安装过程不执行提交或推送。

## 一、盘点路径并确认署名

1. Codex 与 Antigravity App/CLI 默认安装到 `~/.agents/skills/su-git-commit-push`，独立 IDE 使用其对应全局技能目录。PowerShell 用 `Join-Path $HOME '.agents/skills/su-git-commit-push'`，CMD 用 `"%USERPROFILE%\.agents\skills\su-git-commit-push"`，POSIX Shell 用 `"$HOME/.agents/skills/su-git-commit-push"`。向原生程序或 .NET API 传入展开后的路径，勿传字面量 `~` 或 `%USERPROFILE%`。
2. 只读检查目标、当前工作区各级技能目录、`~/.codex/skills/`、`~/.gemini/config/skills/`、`~/.gemini/skills/`、`~/.gemini/antigravity-cli/skills/` 和独立 IDE 全局目录（如 `~/.gemini/antigravity/skills/`）。标明同名副本及加载顺序，尤其检查 Antigravity 是否优先采用 `~/.gemini/config/skills/`。
3. 先向我确认 `【】` 内的署名（默认 `苏忆`，已有自定义值时一并提示）。拒绝换行和控制字符。去除两端空白，首尾各最多剥离一个自带的 `【` 和 `】`，再去除两端空白。结果必须是非空单行，仍含 `【】`、`[]` 或 `［］` 中任一字符时请我重新指定。

## 二、构造最终候选

1. 在目标目录外的临时区收齐以下两个白名单文件。可通过 `git ls-remote https://github.com/suyi-92/SuPrompt.git refs/heads/main` 解析提交 SHA 后将两个 Raw 地址中的 `main` 换成同一 SHA（避免触发 GitHub API 匿名限流），或从同仓库一次 `--depth 1` 浅克隆中取齐两份文件（直连超时可用本机代理），勿混用版本。
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/su-git-commit-push/SKILL.md`
   - `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/su-git-commit-push/agents/openai.yaml`
2. 确认两文件非空、UTF-8 无 BOM、LF 换行。解析 `SKILL.md` 的 YAML frontmatter 和 `agents/openai.yaml`，核对 `name: su-git-commit-push`、描述及界面配置。
3. 仅在临时 `SKILL.md` 的提交格式代码块中定位唯一一行 `【苏忆】<本次提交主题概括>`。用确认的署名对该行前缀做**恰好一次字面量替换**，保留主题占位符，复核最终标题和编码。匹配不唯一或校验失败即停止，原安装保持不变。

## 三、比对与安装

1. 用**最终候选**逐文件比对目标和同名副本。完全一致则跳过写入。展示目标路径、实质差异、本地修改和影响，得到我明确同意后才安装或更新。既有 `.git`、额外文件和其他副本先保留，列出仅更新白名单、迁移或去重选项。清理或卸载前另列归属和影响，单独征得同意。
2. 写前复核目标未变。保留非白名单内容，在同一文件系统上整套原子切换，禁止逐个下载覆盖。无法安全切换或回滚时先停。落盘后逐项与候选核对，失败恢复原安装。不得引入新的 `.git` 或临时文件，最后只清理本次临时区。

## 四、验证与使用

- 分别报告**已写入**（路径、版本、文件及署名，未写则说明）、**已发现**（客户端技能列表及来源）和**已确认生效**（新会话实际加载该副本并只读起草出正确署名）。没有证据的阶段标为待验证。
- Codex 可用 `$su-git-commit-push`，Antigravity 可用自然语言触发。未刷新时可新开会话、在支持的 CLI 中用 `/skills reload` 或自行重启客户端。
- 「本次提交总结」「拟提交信息」严格只读。明确说「提交」默认含核验后的普通推送，仅本地需明说「不推送」。单说「推送」仅处理已有提交。
