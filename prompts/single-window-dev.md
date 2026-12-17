# `single-window-dev` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex
- **技能来源**：`https://github.com/suyi-92/SuPrompt`（`skills/single-window-dev/`）
- **最后更新**：2026-12-17

---

请帮我安装单窗口开发协作技能 `single-window-dev`。全程保留我原有的其他技能、配置与聊天记录，不要强制重启客户端：

## 一、确定安装路径与旧版本检测

1. 默认安装到用户主目录下的 `~/.agents/skills/single-window-dev`（Windows 为 `%USERPROFILE%\.agents\skills\single-window-dev`）。
2. 检查目标目录是否已存在旧版 `single-window-dev`：若已存在且与远端内容有实质差异，先列出差异并征得我同意后再覆盖，不要静默覆盖。

## 二、下载并安装技能文件

1. 创建目标目录 `~/.agents/skills/single-window-dev` 及子目录 `agents/`、`references/`。
2. 优先直接从 GitHub Raw 下载以下 3 个文件，按对应相对路径写入（UTF-8 无 BOM、LF 换行；若直连超时，可临时走本机代理，或浅克隆 `https://github.com/suyi-92/SuPrompt.git` 到临时目录后复制 `skills/single-window-dev/` 内的全部文件并清理临时目录）：
   - `SKILL.md`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/single-window-dev/SKILL.md`
   - `agents/openai.yaml`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/single-window-dev/agents/openai.yaml`
   - `references/task-records.md`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/single-window-dev/references/task-records.md`
3. 确认目标目录中仅包含上述技能文件，不残留 `.git` 或临时文件。

## 三、验证与收尾指引

1. 核对以下 3 个文件均存在、非空且中文编码正常：
   - `~/.agents/skills/single-window-dev/SKILL.md`（检查 frontmatter 为 `name: single-window-dev`）
   - `~/.agents/skills/single-window-dev/agents/openai.yaml`
   - `~/.agents/skills/single-window-dev/references/task-records.md`
2. 向我汇总安装路径、落地文件清单与校验结果，并提醒：在 Codex 对话中输入 `$single-window-dev` 启用（若技能列表未立即刷新，重启 Codex 即可）。
