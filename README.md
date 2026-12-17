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

复制下方一句话发给 Antigravity（新建对话）：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/antigravity-setup.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中全部步骤为我完成环境配置。
```

### 安装 `su-git-commit-push` 技能（Git 提交与推送）

复制下方一句话发给 Codex 或 Antigravity：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/su-git-commit-push.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中步骤为我完成安装。
```

### 安装 `single-window-dev` 技能（单窗口开发协作）

复制下方一句话发给 Codex：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/single-window-dev.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中步骤为我完成安装。
```

---

## 目录结构与新增规范

```text
SuPrompt/
├── .gitattributes                       # 跨平台换行规范
├── .gitignore
├── README.md                            # 总索引 + 每项独立的一句话极短触发提示词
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
