# `su-git-commit-push` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex / Antigravity
- **技能来源**：`https://github.com/suyi-92/SuPrompt`（`skills/su-git-commit-push/`）
- **最后更新**：2026-12-17

---

请帮我安装个人 Git 提交与推送技能 `su-git-commit-push`。全程保留我原有的其他技能、配置与聊天记录，不要强制重启客户端：

## 一、确定安装路径与旧版本检测

1. 默认安装到用户主目录下的 `~/.agents/skills/su-git-commit-push`（Windows 为 `%USERPROFILE%\.agents\skills\su-git-commit-push`；Codex 与 Antigravity 均可原生识别该目录）。
2. 检查目标目录是否已存在旧版 `su-git-commit-push`：
   - 若目标目录内存在旧的 `.git` 目录或旧版本文件，先与远端最新版比对内容差异；若存在本地未同步修改或实质差异，先向我列出差异并征得同意后再覆盖，不要静默覆盖。
   - 若当前环境同时存在 `~/.gemini/config/skills/su-git-commit-push` 重复副本，安装完成后提醒我可以删除该重复目录，避免双份并存导致版本漂移。

## 二、下载并安装技能文件

1. 创建目标目录 `~/.agents/skills/su-git-commit-push` 及子目录 `agents/`。
2. 优先直接从 GitHub Raw 下载以下 2 个文件，按对应相对路径写入（UTF-8 无 BOM、LF 换行；若直连超时，可临时走本机代理，或浅克隆 `https://github.com/suyi-92/SuPrompt.git` 到临时目录后复制 `skills/su-git-commit-push/` 内的全部文件并清理临时目录）：
   - `SKILL.md`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/su-git-commit-push/SKILL.md`
   - `agents/openai.yaml`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/su-git-commit-push/agents/openai.yaml`
3. 确认目标目录中仅包含上述技能文件，不残留 `.git` 或临时文件。

## 三、验证与收尾指引

1. 核对以下文件均存在、非空且中文编码正常：
   - `~/.agents/skills/su-git-commit-push/SKILL.md`（检查 frontmatter 为 `name: su-git-commit-push` 且包含 `【苏忆】` 提交格式）
   - `~/.agents/skills/su-git-commit-push/agents/openai.yaml`
2. 向我汇总安装路径、落地文件清单与校验结果，并提醒：
   - **Codex**：在对话中输入 `$su-git-commit-push` 显式启用（若技能列表未刷新，重启 Codex 即可）。
   - **Antigravity**：自动发现 `~/.agents/skills/` 中的技能（如未立即识别，开启新会话或重启客户端）。
   - **常用触发方式**：说「本次提交总结」或「拟提交信息」仅只读起草提交文案；明确要求「提交」或「提交并推送」时才执行 Git 写操作。
