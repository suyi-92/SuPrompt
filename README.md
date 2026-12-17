# SuPrompt

个人常用工具与开发环境的 AI 装机 / 配置提示词库。  
完整执行文档统一存放在 [`prompts/`](prompts/)，本页仅保留**一句话极短触发提示词**，换新机或重装环境时直接复制发给 AI 即可。

## 提示词索引

| 工具 / 场景 | 完整文档 | 适用平台 | 更新日期 |
| --- | --- | --- | --- |
| Antigravity 增强环境（`agy-fast` + `Agy Powertools` + 免 TUN 代理 + 侧栏精简 CSS） | [prompts/antigravity-setup.md](prompts/antigravity-setup.md) | Windows / macOS / Linux | 2026-12-17 |

---

## 极短触发提示词

### Antigravity 增强环境一键配置

复制下方一句话发给 Antigravity（新建对话）：

```text
请读取 https://raw.githubusercontent.com/suyi-92/SuPrompt/main/prompts/antigravity-setup.md（若直连超时可临时走本机代理或先克隆 https://github.com/suyi-92/SuPrompt.git），并严格按其中全部步骤为我完成环境配置。
```

---

## 目录结构与新增规范

```text
SuPrompt/
├── README.md                    # 索引表 + 各工具的一句话极短触发提示词
└── prompts/
    ├── _template.md             # 新增工具提示词的标准模板
    └── antigravity-setup.md     # Antigravity 增强环境完整安装与配置提示词
```

新增工具提示词时：
1. 复制 [prompts/_template.md](prompts/_template.md) 为 `prompts/<tool>-setup.md` 并补全完整执行步骤；
2. 在本页「提示词索引」加一行，并在「极短触发提示词」补一段对应的 Raw URL 一句话触发词。
