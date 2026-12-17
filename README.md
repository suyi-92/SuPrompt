# SuPrompt

个人常用工具与开发环境的 **AI 装机配置提示词** 与 **个人 Skills** 仓库。  
完整配置文档统一存放在 [`prompts/`](prompts/)，可安装技能统一存放在 [`skills/`](skills/)，换新机或重装环境时复制一句话发给 AI 或运行一键脚本即可。

---

## 一、装机 / 环境配置提示词（`prompts/`）

| 工具 / 场景 | 完整文档 | 适用平台 | 更新日期 |
| --- | --- | --- | --- |
| Antigravity 增强环境（`agy-fast` + `Agy Powertools` + 免 TUN 代理 + 侧栏精简 CSS） | [prompts/antigravity-setup.md](prompts/antigravity-setup.md) | Windows / macOS / Linux | 2026-12-17 |

### 一句话触发：Antigravity 增强环境一键配置

复制下方一句话发给 Antigravity（新建对话）：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/antigravity-setup.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中全部步骤为我完成环境配置。
```

---

## 二、个人 Skills（`skills/`）

| Skill | 入口文档 | 说明 | 适用客户端 |
| --- | --- | --- | --- |
| `su-git-commit-push` | [skills/su-git-commit-push/SKILL.md](skills/su-git-commit-push/SKILL.md) | 按实时 Git 状态起草 `【苏忆】` 格式中文提交信息，或按授权范围完成提交、提交后校验与安全推送（“本次提交总结”/“拟提交信息”严格只读） | Codex / Antigravity |
| `single-window-dev` | [skills/single-window-dev/SKILL.md](skills/single-window-dev/SKILL.md) | 单窗口开发协作：主对话统一调度执行子代理与独立审阅子代理，确认开始后完成实现、验证、返修与隔离本地提交 | Codex |

### 方式 1：一句话让 AI 自动安装（换新机推荐）

复制下方一句话发给 Codex 或 Antigravity：

```text
请克隆或读取 https://github.com/suyi-92/SuPrompt.git 中的 skills/ 目录，将里面的全部个人 Skills（su-git-commit-push、single-window-dev）安装到我的本地 Skills 目录（Codex 放到 ~/.agents/skills，Antigravity 放到 ~/.gemini/config/skills；若目标目录已存在同名技能，请先比对差异再询问是否覆盖），完成后列出安装路径。
```

### 方式 2：一键脚本安装

脚本默认**不会覆盖**已存在的同名技能目录（安全跳过并提示）；需要更新时显式追加 `-Force` / `--force`，预览变更可加 `-DryRun` / `--dry-run`。

**Windows（PowerShell）**：

```powershell
git clone https://github.com/suyi-92/SuPrompt.git
Set-Location ./SuPrompt

# 列出可用 Skills
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-skills.ps1 -List

# 默认安装全部 Skills 到 Codex (~/.agents/skills)
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-skills.ps1

# 同时安装到 Codex 与 Antigravity (~/.gemini/config/skills)
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-skills.ps1 -Target both

# 仅安装或覆盖更新指定 Skill
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-skills.ps1 -Target antigravity -Skill su-git-commit-push -Force
```

**macOS / Linux（Bash）**：

```bash
git clone https://github.com/suyi-92/SuPrompt.git
cd SuPrompt

# 查看可用 Skills
bash ./scripts/install-skills.sh --list

# 默认安装到 Codex (~/.agents/skills)；可改为 --target antigravity 或 --target both
bash ./scripts/install-skills.sh --target both

# 仅安装或覆盖更新指定 Skill
bash ./scripts/install-skills.sh --target codex --skill su-git-commit-push --force
```

**使用 Skills CLI（可选）**：

```bash
npx skills add suyi-92/SuPrompt
```

### 使用与激活

- **Codex**：默认从 `~/.agents/skills` 加载，在对话中输入 `$su-git-commit-push` 或 `$single-window-dev` 启用；未刷新列表时重启 Codex。
- **Antigravity**：自动发现 `~/.gemini/config/skills` 与 `~/.agents/skills` 中的技能，对话中直接描述需求或提及技能名称即可触发。

---

## 三、目录结构与新增规范

```text
SuPrompt/
├── .gitattributes                       # 跨平台换行规范（文档/Shell 用 LF，PowerShell 用 CRLF）
├── .gitignore
├── README.md                            # 总索引、一句话触发提示词与安装指引
├── prompts/
│   ├── _template.md                     # 新增工具配置提示词的标准模板
│   └── antigravity-setup.md             # Antigravity 增强环境完整配置提示词
├── scripts/
│   ├── install-skills.ps1               # Windows Skills 一键安装/更新脚本
│   └── install-skills.sh                # macOS / Linux Skills 一键安装/更新脚本
└── skills/
    ├── single-window-dev/               # 单窗口开发协作 Skill
    │   ├── SKILL.md
    │   ├── agents/openai.yaml
    │   └── references/task-records.md
    └── su-git-commit-push/              # SU Git 提交与推送 Skill
        ├── SKILL.md
        └── agents/openai.yaml
```

**新增内容规范**：
- **新增 Prompt**：复制 [prompts/_template.md](prompts/_template.md) 为 `prompts/<tool>-setup.md`，并在本页「一、装机 / 环境配置提示词」补充索引与 Raw URL 一句话触发词。
- **新增 Skill**：在 `skills/<skill-name>/` 下放入 `SKILL.md`（及可选 `agents/`、`references/` 等目录），安装脚本会自动发现新技能，只需在本页「二、个人 Skills」索引表补一行说明即可。
