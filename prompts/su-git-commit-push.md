# `su-git-commit-push` 技能安装提示词

- **适用平台**：Windows / macOS / Linux
- **适用客户端**：Codex / Antigravity
- **技能来源**：`https://github.com/suyi-92/SuPrompt`（`skills/su-git-commit-push/`）
- **最后更新**：2026-12-17

---

请帮我安装个人 Git 提交与推送技能 `su-git-commit-push`。全程保留我原有的其他技能、配置与聊天记录，不要强制重启客户端：

## 一、确认提交标题前缀与安装路径

1. **确认 `【】` 内的署名前缀（必选）**：在写入技能文件前，先向我确认提交标题模板 `【<署名>】<本次提交主题概括>` 中 `【】` 内应填写什么内容（默认值为 `苏忆`，我也可以指定其他姓名、昵称或简称）。待我回复确认后再继续执行安装。
2. **确定安装路径**：默认安装到用户主目录下的 `~/.agents/skills/su-git-commit-push`（Windows 为 `%USERPROFILE%\.agents\skills\su-git-commit-push`；适用于 Codex 与 Antigravity App/CLI；若使用 Antigravity 独立 IDE，请按其对应全局技能目录安装）。
3. **冲突与既有文件检查**：
   - 若目标目录已存在同名技能，先将本地文件与远端最新版比对；存在实质内容差异、本地未提交修改或既有 `.git` 工作树时，先展示差异并征得我同意后再覆盖或迁移，禁止静默覆盖或擅自删除既有文件。
   - 若同时检测到 `~/.gemini/config/skills/su-git-commit-push` 存在同名目录，先比对两者内容并告知 **Antigravity App/CLI 会优先加载 `~/.gemini/config/skills/`**：
     - 若确认两处内容一致，向我说明可按需去重以避免后续版本漂移；
     - 若存在独立修改，保留原件并说明差异及迁移选项，不要直接建议删除。

## 二、下载技能文件并应用确认的 `【】` 前缀

1. 创建目标目录（默认 `~/.agents/skills/su-git-commit-push`）及子目录 `agents/`。
2. 优先从 GitHub Raw 下载以下 2 个文件并按相同相对路径写入（UTF-8 无 BOM、LF 换行；若直连超时可临时走本机代理，或浅克隆同仓库到临时目录后复制 `skills/su-git-commit-push/` 内的全部文件并清理临时目录）：
   - `SKILL.md`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/su-git-commit-push/SKILL.md`
   - `agents/openai.yaml`：
     `https://raw.githubusercontent.com/suyi-92/SuPrompt/main/skills/su-git-commit-push/agents/openai.yaml`
3. **应用提交前缀**：若第 1 步我指定了非默认内容 `<自定义标识>`，将落地后的 `<目标目录>/SKILL.md` 提交格式模板中的 `【苏忆】` 替换为 `【<自定义标识>】`（仅替换提交格式模板中的该前缀，不改动其他规则）；若我选择默认，则保留 `【苏忆】` 不变。
4. 本次安装过程不得向目标目录引入新的 `.git` 目录或临时文件。

## 三、验证与收尾指引

1. 核对以下文件均存在、非空且中文编码正常：
   - `<目标目录>/SKILL.md`（检查 frontmatter 为 `name: su-git-commit-push`，且提交格式模板中的前缀已准确生效为第 1 步确认的 `【<最终标识>】`）
   - `<目标目录>/agents/openai.yaml`
2. 向我汇总安装路径、生效的 `【】` 署名前缀、文件清单、是否存在高优先级同名目录以及校验结果，并提醒：
   - **Codex**：在对话中输入 `$su-git-commit-push` 显式启用（若技能列表未刷新，重启 Codex 即可）。
   - **Antigravity**：App/CLI 自动发现 `~/.agents/skills/`（独立 IDE 以对应全局目录为准；如未立即刷新，开启新会话或重启客户端）。
   - **触发与授权说明**：说「本次提交总结」或「拟提交信息」仅只读起草提交文案；明确说「提交」默认在提交并校验后顺带普通推送（仅本地提交请明说「仅本地 / 不推送」）；单独说「推送」仅处理已有本地提交。
