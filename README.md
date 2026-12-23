# SuPrompt

个人常用工具、开发环境与 AI 技能的安装 / 配置提示词库。  
完整执行文档存放在 [`prompts/`](prompts/)，自托管 Skill 本体存放在 [`skills/`](skills/)。从索引找到需要的项目，复制对应的一行提示词发给适用客户端即可。

## 提示词索引

| 工具 / 技能 | 完整执行提示词 | 适用客户端 / 平台 | 更新日期 |
| --- | --- | --- | --- |
| Antigravity 增强环境（`agy-fast` + `Agy Powertools` + 可选代理 + 侧栏精简 CSS） | [prompts/antigravity-setup.md](prompts/antigravity-setup.md) | Antigravity（Windows / macOS / Linux） | 2026-12-17 |
| `SuHelm`（Antigravity 调度本机 Codex CLI / Desktop 协作 Skill） | [prompts/suhelm.md](prompts/suhelm.md)（来源：[suyi-92/SuHelm](https://github.com/suyi-92/SuHelm)） | Antigravity（Windows / macOS / Linux） | 2026-12-17 |
| `su-git-commit-push`（Git 规范中文提交与安全推送 Skill） | [prompts/su-git-commit-push.md](prompts/su-git-commit-push.md)（本体：[skills/su-git-commit-push/](skills/su-git-commit-push/)） | Codex / Antigravity（Windows / macOS / Linux） | 2026-12-17 |
| `single-window-dev`（单窗口开发协作 Skill） | [prompts/single-window-dev.md](prompts/single-window-dev.md)（本体：[skills/single-window-dev/](skills/single-window-dev/)） | Codex（Windows / macOS / Linux） | 2026-12-17 |
| `paper-figures`（顶刊科研作图规范、配色脚本与 `-O` 安全 PDF/PNG 门禁 Skill） | [prompts/paper-figures.md](prompts/paper-figures.md)（本体：[skills/paper-figures/](skills/paper-figures/)） | Codex / Antigravity / Claude Code 等（Windows / macOS / Linux） | 2026-12-23 |
| 全局 Skills 自动更新（扫描 `.agents` / `.codex` / `.gemini` / `.claude` 等全局技能目录） | [prompts/update-skills.md](prompts/update-skills.md) | Codex / Antigravity / Claude Code 等（Windows / macOS / Linux） | 2026-12-23 |

---

## 极短触发提示词（按需单独复制）

### Antigravity 增强环境一键配置

> **包含内容**：排查本机已有第三方反重力代理工具避免冲突，安装 `agy-fast` + `Agy Powertools`，写入精简中文界面与统计偏好、左侧栏紧凑自定义 CSS，并按需配置代理及 Windows 直启快捷方式。  
> **使用注意**：全程不强制重启客户端，保留原有账号与聊天记录；若检测到冲突代理工具会先汇报并待确认后给出停用/卸载指引，生成桌面快捷方式 `Antigravity (Powertools).lnk` 时改用该入口启动。

复制下方一句话发给 **Antigravity**（新建对话）：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/antigravity-setup.md（直连超时可用本机代理或克隆同仓库读取），并严格按其中步骤为我完成环境配置。
```

### 安装 `SuHelm` 技能（Antigravity 调度本机 Codex 协作）

> **作用说明**：零依赖（Node.js ≥ 20）将多文件编码、重构、测试与只读代码审计在后台委托给本机 Codex CLI / Desktop，完成后自动回调摘要、Git 范围审计与宿主机复验结果。  
> **安装与用法**：克隆官方仓库到 `~/.gemini/config/skills/SuHelm` 并运行 `suhelm.mjs doctor` 体检；安装后在 Antigravity 对话中直接说明交给 Codex 执行或审计即可触发。

复制下方一句话发给 **Antigravity**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/suhelm.md（直连超时可用本机代理或克隆同仓库读取），并严格按其中步骤为我完成安装。
```

### 安装 `su-git-commit-push` 技能（Git 提交与推送）

> **作用说明**：「本次提交总结」「拟提交信息」**严格只读**；明确说「提交」默认含核验后的普通推送（仅本地需明说），单说「推送」仅处理已有提交。  
> **安装与用法**：安装前先确认 `【】` 内的署名（默认 `苏忆`），默认装到 `~/.agents/skills/su-git-commit-push`（独立 IDE 按对应全局目录处理）；Codex 用 `$su-git-commit-push` 触发，Antigravity 自动识别。

复制下方一句话发给 **Codex** 或 **Antigravity**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/su-git-commit-push.md（直连超时可用本机代理或克隆同仓库读取），并严格按其中步骤为我完成安装。
```

### 安装 `single-window-dev` 技能（单窗口开发协作）

> **作用说明**：主窗分阶段互斥调度执行与独立只读审阅，确认开始后按授权范围实施与验证，本地提交遵循仓库约定，**推送另行授权**。  
> **安装与用法**：默认装到 `~/.agents/skills/single-window-dev`；在 Codex 中输入 `$single-window-dev` 或明确要求单窗口协作即可启用，可随时暂停或退出。

复制下方一句话发给 **Codex**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/single-window-dev.md（直连超时可用本机代理或克隆同仓库读取），并严格按其中步骤为我完成安装。
```

### 安装 `paper-figures` 技能（顶刊科研作图规范与自动化门禁）

> **作用说明**：提供 IEEE/JCP（方案 A）、Nature 子刊（方案 B）与 ACM TOG/SIGGRAPH（方案 C）三套实证配色和制图规范，内置可直接导入的 `plot_style.py`、`chart_recipes.py` 与 `-O` 安全 `verify_plot.py` 硬门禁脚本，以及 3D 示意图双管线参考。  
> **安装与用法**：默认装到 `~/.agents/skills/paper-figures`（不自动安装 Python 依赖，运行脚本需 `matplotlib>=3.8`、`numpy`、`Pillow`、`PyMuPDF`）；Codex 用 `$paper-figures` 触发，Antigravity 等客户端自动识别。

复制下方一句话发给 **Codex**、**Antigravity** 或 **Claude Code**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/paper-figures.md（直连超时可用本机代理或克隆同仓库读取），并严格按其中步骤为我完成安装。
```

### 全局 Skills 自动扫描与更新

> **作用说明**：自动扫描 `.agents` / `.agent` / `.codex` / `.gemini` / `.claude` 等全局技能目录，比对 `SuPrompt` 自托管技能与独立 Git 仓库，识别多目录重复副本并保留 `su-git-commit-push` 自定义署名。  
> **使用注意**：先展示盘点表与实质差异，**经你明确确认后才更新**选定目录；无差异项自动跳过，清理重复副本需单独确认。

复制下方一句话发给 **Codex**、**Antigravity** 或 **Claude Code**：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/update-skills.md（直连超时可用本机代理或克隆同仓库读取），并严格按其中步骤扫描全局已安装的 Skills，经我确认后更新。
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
│   ├── paper-figures.md                 # paper-figures 科研作图技能独立安装提示词
│   ├── single-window-dev.md             # single-window-dev 技能独立安装提示词
│   ├── su-git-commit-push.md            # su-git-commit-push 技能独立安装提示词
│   ├── suhelm.md                        # SuHelm 多 Agent 调度技能安装提示词
│   └── update-skills.md                 # 全局 Skills 自动扫描与更新提示词
└── skills/                              # 自托管的 Skill 文件本体（供上方安装提示词直接拉取）
    ├── paper-figures/
    │   ├── SKILL.md
    │   ├── agents/openai.yaml
    │   ├── references/palettes-and-3d.md
    │   └── scripts/
    │       ├── plot_style.py
    │       ├── chart_recipes.py
    │       └── verify_plot.py
    ├── single-window-dev/
    │   ├── SKILL.md
    │   ├── agents/openai.yaml
    │   └── references/task-records.md
    └── su-git-commit-push/
        ├── SKILL.md
        └── agents/openai.yaml
```

新增工具配置提示词或 Skill 时，请参考 [prompts/_template.md](prompts/_template.md) 并按 [AGENTS.md](AGENTS.md) 中的同步清单更新索引、极短触发词、简短注释与目录树。
