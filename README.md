# SuPrompt

个人常用工具、开发环境与 AI 技能的安装 / 配置提示词库。  
完整执行文档统一存放在 [`prompts/`](prompts/)，自托管的 Skill 文件本体存放在 [`skills/`](skills/)；本页仅保留**总索引与每项独立的一句话极短触发提示词**，想装哪一项直接复制对应那一行丢给 AI（Codex / Antigravity）即可。

## 提示词索引

| 工具 / 技能 | 完整安装提示词 | 适用客户端 / 平台 | 更新日期 |
| --- | --- | --- | --- |
| Antigravity 增强环境（`agy-fast` + `Agy Powertools` + 免 TUN 代理 + 侧栏精简 CSS） | [prompts/antigravity-setup.md](prompts/antigravity-setup.md) | Antigravity（Windows / macOS / Linux） | 2026-12-17 |
| `su-git-commit-push`（Git 规范中文提交与安全推送 Skill） | [prompts/su-git-commit-push.md](prompts/su-git-commit-push.md)（本体：[skills/su-git-commit-push/](skills/su-git-commit-push/)） | Codex / Antigravity | 2026-12-17 |
| `single-window-dev`（单窗口开发协作 Skill） | [prompts/single-window-dev.md](prompts/single-window-dev.md)（本体：[skills/single-window-dev/](skills/single-window-dev/)） | Codex | 2026-12-17 |

---

## 极短触发提示词（按需单独复制）

### Antigravity 增强环境一键配置

> **包含内容**：安装 `agy-fast` + `Agy Powertools`（不装 `Obsidian Prism`），写入精简中文界面与统计偏好、左侧栏紧凑自定义 CSS，并生成 Windows 免 TUN 代理直启快捷方式。  
> **使用注意**：全程不强制重启客户端，保留原有账号与聊天记录；完成后改用桌面 `Antigravity (Powertools).lnk` 重启即可（侧栏样式支持热重载调整）。

复制下方一句话发给 **Antigravity**（新建对话）：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/antigravity-setup.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中全部步骤为我完成环境配置。
```

### 安装 `su-git-commit-push` 技能（Git 提交与推送）

> **作用说明**：基于实时 Git 状态起草 `【苏忆】` 固定格式中文提交信息，或按授权范围执行安全暂存、提交后校验与远端推送；仅说「本次提交总结 / 拟提交信息」时严格只读，绝不误提交。  
> **安装与用法**：安装到 `~/.agents/skills/su-git-commit-push`（Codex 与 Antigravity 共用，兼容 Windows PowerShell 5.1 中文编码）；Codex 中输入 `$su-git-commit-push` 触发，Antigravity 自动识别。

复制下方一句话发给 **Codex** 或 **Antigravity**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/su-git-commit-push.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中步骤为我完成安装。
```

### 安装 `single-window-dev` 技能（单窗口开发协作）

> **作用说明**：在单个 Codex 主对话中统一调度 1 个执行子代理 + 1 个独立只读审阅子代理，先讨论方案、经你确认「开始」后自主完成实现、验证、返修与隔离本地提交（推送仍需另行指令）。  
> **安装与用法**：安装到 `~/.agents/skills/single-window-dev`（附带任务记录与交接模板 `references/task-records.md`）；在 Codex 对话中输入 `$single-window-dev` 启用。

复制下方一句话发给 **Codex**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/single-window-dev.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中步骤为我完成安装。
```

---

## 目录结构与新增规范

```text
SuPrompt/
├── AGENTS.md                            # 本仓库协作约束、写作规范与操作习惯
├── .gitattributes                       # 跨平台换行规范
├── .gitignore
├── README.md                            # 总索引 + 每项独立的一句话极短触发提示词与简注
├── prompts/
│   ├── _template.md                     # 新增提示词的标准模板
│   ├── antigravity-setup.md             # Antigravity 增强环境完整配置提示词
│   ├── single-window-dev.md             # single-window-dev 技能独立安装提示词
│   └── su-git-commit-push.md            # su-git-commit-push 技能独立安装提示词
└── skills/                              # 自托管的 Skill 文件本体（供上方安装提示词直接拉取）
    ├── single-window-dev/
    │   ├── SKILL.md
    │   ├── agents/openai.yaml
    │   └── references/task-records.md
    └── su-git-commit-push/
        ├── SKILL.md
        └── agents/openai.yaml
```

新增内容时：
1. **新增工具配置提示词**：复制 [prompts/_template.md](prompts/_template.md) 为 `prompts/<tool>-setup.md` 并补全完整步骤；
2. **新增可安装 Skill**：将 Skill 文件本体放入 `skills/<skill-name>/`，并在 `prompts/<skill-name>.md` 补一份对应安装提示词；
3. 在本页「提示词索引」加一行，并在「极短触发提示词」补一段对应的 Raw URL 一句话触发词。
