# Antigravity 增强环境完整配置提示词

- **适用平台**：Windows / macOS / Linux（含可选的 Windows 代理直启快捷方式）
- **核心组件**：`agy-fast` + `Agy Powertools`
- **最后更新**：2026-12-17

---

请帮我配置一套清爽稳定的 Antigravity 增强环境（安装 `agy-fast` 与 `Agy Powertools`）。全程不要强制关闭或重启当前客户端，并保留我原有的其他插件、账号配置和聊天记录：

## 一、前置环境与第三方代理工具检测

1. 检查本机 Node.js（需 `>= 22.13`）和 Git 环境。
2. 检查本机是否已安装其他 Antigravity 代理、注入或网关工具，重点排查以下两类：
   - **客户端级代理注入 / 包装工具**（最容易与 `Agy Powertools` 内置代理冲突）：例如 `yuaotian/antigravity-proxy`（检查 Antigravity 安装目录中是否存在非官方注入 DLL 如 `version.dll` 及对应代理配置/VSIX、桌面或开始菜单中的代理快捷方式、`~/.gemini/antigravity-proxy`）、`ccpopy/antissh`（Linux / WSL / SSH 下的 `graftcp` 包装器），以及其他带 `--proxy-server` 或自定义代理环境变量的启动入口。
   - **常见开源 Antigravity 网关 / 管理工具**：例如 `Antigravity-Manager` / `Antigravity-Tools`、`Antigravity2API`、`antigravity-claude-proxy` 等；检查其是否有正在运行的服务进程、本地端口占用或接管 Antigravity 网络/账号的设置。
   - **安全处理原则**：若检测到上述工具，**先只读记录其路径、归属与现有代理地址，不要擅自删除或修改**；向我汇报排查结果并确认是否沿用其代理地址，涉及停用或卸载时待收尾阶段经我确认再处理。

## 二、按顺序安装两个插件（客户端内完成）

1. **安装 `agy-fast`**（https://github.com/INK-Q/agy-fast）：
   - 克隆或更新到 `~/.gemini/config/plugins/agy-fast`（若目标目录已有本地未提交修改，先说明差异并征得我同意再更新；若直连缓慢，仅在当前 git 命令临时走本机代理）。
   - 运行健康检查校验，并确认插件已识别且启用：
     - Windows（PowerShell）：`node "$HOME/.gemini/config/plugins/agy-fast/scripts/install.mjs" doctor`
     - macOS / Linux：`node ~/.gemini/config/plugins/agy-fast/scripts/install.mjs doctor`
2. **安装 `Agy Powertools`**（https://github.com/WhiteBr1ck/agy-powertools）：
   - 使用 `--depth 1` 浅克隆到临时目录，阅读 `README.md` 和 `docs/INSTALL_AGENT.md`，运行自带统一安装器：
     - Windows：`powershell -NoProfile -ExecutionPolicy Bypass -File ./install.ps1`
     - macOS / Linux：`sh ./install.sh`
   - 核对 `~/.gemini/config/plugins/agy-powertools/.agy-install.json` 版本号，确认插件已启用并清理临时目录。

## 三、写入 Powertools 精简配置与自定义侧栏样式

### 1. 合并写入 `settings.json`

读取 `~/.gemini/antigravity/plugin_data/agy-powertools/settings.json`（若已存在），将现有配置与以下偏好进行比对；**若现有字段与目标值存在实质差异（如已有自定义主题、语言、代理或多账号设置），先展示差异并征得我同意后再写入**（仅更新确认后的指定字段，保留其余默认值与已有配置）：

- **界面与外观**：`language: "zh-CN"`、`localizeHostUi: true`、`compact: true`、`customCssEnabled: true`、`customCssTheme: "default"`；关闭其余装饰外观与动效（`userBubbleTint`、`composerWorkingBeam`、`sidebarRunningBeam`、`composerQuotaHalo`、`titlebarQuickPanel` 均为 `false`）。
- **统计与底栏**：`contextRing: true`、`speedStats: true`、`composerQuota: true`、`composerQuotaWindow: "both"`（5 小时 + 周限额）、`timing: true`、`includeCliUsage: true`；关闭 `progress`、`progressOrb`、`overviewQuota`、`subagentTelemetry`、`turnMeta`、`toolDetails`。
- **会话与侧栏**：`autoCollapseMcpTools: true`（`autoCollapseMcpMode: "done"`）、`responseBranch: true`、`messageEdit: true`、`fileContextMenu: true`、`sshCommandPaste: true`、`sidebarFolderDrop: true`、`keepTurnOutline: true`、`keepOverviewOpen: true`、`taskbarBadge: true`；关闭 `efficientIO`（交由 `agy-fast` 负责，避免重复提示词）、`stageUpdates`、`pasteCollapse`、`composerGitBar`、`autoAllow`、`betaThinkingTranslate`、`externalSubagents`。
- **系统与网络**：`updateChannel: "stable"`、`autoCheckUpdates: true`、`autoInstallUpdates: false`、`contextLimit: 0`、`multiAccount: false`；**仅在我明确需要为 Antigravity 单独配置代理并确认代理地址时**（例如确认沿用第 1 步在已有代理工具中读到的地址，或我另行指定的本地代理地址），才设置 `proxyEnabled: true`、`proxyUrl: "<用户确认的代理地址>"`、`proxyBypass: "localhost,127.0.0.1,::1"`，否则保留原有网络设置。

### 2. 写入 `custom.css`（左侧栏紧凑 + 置顶单行 + 新建会话扁平化）

检查 `~/.gemini/antigravity/plugin_data/agy-powertools/custom.css`：若文件已存在，先读取内容并与下方规则比对；存在原有自定义规则或实质差异时，先展示差异并征得我同意后再以独立区块合并或写入，禁止静默覆盖：

```css
/* ==========================================================================
   左侧边栏与会话列表紧凑排版
   如需临时关闭：Powertools → 设置 → 常规与外观 → 关闭「自定义样式 (CSS)」
   ========================================================================== */

/* 快捷微调参数（支持在 Powertools 中热重载，无需重启） */
:root {
  --pt-sb-nav-height: 25px;     /* 顶部导航项高度（新建会话 / 自动化 / 插件 / Powertools） */
  --pt-sb-row-height: 22px;     /* 会话行最小高度（调小更密，调大更松） */
  --pt-sb-row-py: 4px;          /* 会话行上下内边距（调小更密，调大更松） */
  --pt-sb-row-gap: 0px;         /* 相邻会话行间距（0px 最紧凑，调大增加行距） */
  --pt-sb-title-size: 13px;     /* 会话标题字号 */
  --pt-sb-title-lh: 1.25;       /* 会话标题行高 */
  --pt-sb-group-height: 23px;   /* 项目分组头高度 */
  --pt-sb-group-size: 12px;     /* 项目分组头字号 */
  --pt-sb-group-mt: 4px;        /* 不同项目分组之间的上间距（调小更密，调大更松） */
}

/* 1. 左侧顶部导航项（新建会话 / 自动化 / 插件 / Powertools） */
[data-testid="sidebar-navigation-items"] {
  gap: 1px !important;
}

[data-testid="sidebar-navigation-items"] :is(a, button, [role="button"]) {
  height: var(--pt-sb-nav-height) !important;
  min-height: var(--pt-sb-nav-height) !important;
  padding-block: 2px !important;
  font-size: var(--pt-sb-title-size) !important;
  line-height: var(--pt-sb-title-lh) !important;
}

/* 1b. 「+ 新建会话」改为透明扁平风格（去掉常驻灰底/边框/投影，仅悬停显底色，不影响其他导航项选中态） */
[data-testid="sidebar-navigation-items"] :is(a, button, [role="button"]):not([href="/automations"]):not([href="/customizations"]):not([href="/powertools"]):not([data-testid="agy-management-trigger"]):not([aria-current="page"]),
:is([role="navigation"], aside):has([data-testid="sidebar-navigation-items"]) :is(
  [data-testid*="new-conversation"],
  [data-testid*="new-chat"],
  [aria-label="New Conversation"],
  [data-agy-original-aria-label="New Conversation"],
  [aria-label="新建会话"],
  :is(div, section):has(+ [data-testid="sidebar-navigation-items"]) > :is(a, button, [role="button"]),
  :is(a, button, [role="button"]):has(+ [data-testid="sidebar-navigation-items"])
):not([href="/automations"]):not([href="/customizations"]):not([href="/powertools"]):not([data-testid="agy-management-trigger"]):not([aria-current="page"]) {
  height: var(--pt-sb-nav-height) !important;
  min-height: var(--pt-sb-nav-height) !important;
  background: transparent !important;
  background-color: transparent !important;
  border-color: transparent !important;
  box-shadow: none !important;
}

[data-testid="sidebar-navigation-items"] :is(a, button, [role="button"]):not([href="/automations"]):not([href="/customizations"]):not([href="/powertools"]):not([data-testid="agy-management-trigger"]):hover,
:is([role="navigation"], aside):has([data-testid="sidebar-navigation-items"]) :is(
  [data-testid*="new-conversation"],
  [data-testid*="new-chat"],
  [aria-label="New Conversation"],
  [data-agy-original-aria-label="New Conversation"],
  [aria-label="新建会话"],
  :is(div, section):has(+ [data-testid="sidebar-navigation-items"]) > :is(a, button, [role="button"]),
  :is(a, button, [role="button"]):has(+ [data-testid="sidebar-navigation-items"])
):not([href="/automations"]):not([href="/customizations"]):not([href="/powertools"]):not([data-testid="agy-management-trigger"]):hover {
  background: var(--sidebar-muted, var(--secondary)) !important;
  background-color: var(--sidebar-muted, var(--secondary)) !important;
  border-color: transparent !important;
  box-shadow: none !important;
}

/* 2. 左侧会话行（已置顶 & 各项目下的会话，保留原有左右缩进） */
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) {
  min-height: var(--pt-sb-row-height) !important;
  height: auto !important;
  padding-block: var(--pt-sb-row-py) !important;
  margin-block: 0 !important;
}

:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) > a,
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) a[href^="/c/"] {
  min-height: var(--pt-sb-row-height) !important;
  padding-block: var(--pt-sb-row-py) !important;
  align-items: center !important;
  gap: 4px !important;
  line-height: var(--pt-sb-title-lh) !important;
}

/* 3. 隐藏「已置顶」会话下方的第二行副标题（如「本机」），压缩为单行
      （尽量避开右侧快捷键、时间戳、状态标记与悬停操作栏） */
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) [data-testid*="subtitle"],
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row):not(.pl-\[30px\]) :is(div.flex-col, div.min-w-0:not(.flex):not(.inline-flex), div.flex-1:not(.flex):not(.inline-flex)) > .text-muted-foreground:not(:first-child):not(.shrink-0):not(.tabular-nums):not(kbd):not(button):not([data-testid*="status"]):not([data-testid*="draft"]):not(.agy-row-actions):not([data-agy-powertools-root]),
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row):not(.pl-\[30px\]) div.flex-col > div:not(:first-child):has(.text-muted-foreground):not(:has(button, kbd, [data-testid*="status"], [data-testid*="draft"], .agy-row-actions, [data-agy-powertools-root])),
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row):not(.pl-\[30px\]) :is(div, span, p).text-muted-foreground.truncate:not(.agy-row-actions):not([data-agy-powertools-root]),
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row):not(.pl-\[30px\]) :is(div, span, p).text-muted-foreground:has(> .truncate, > span.truncate):not(.agy-row-actions):not([data-agy-powertools-root]) {
  display: none !important;
}

/* 4. 会话标题与列内排版 */
:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) span.truncate {
  font-size: var(--pt-sb-title-size) !important;
  line-height: var(--pt-sb-title-lh) !important;
}

:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) .flex-col {
  gap: 0 !important;
  row-gap: 0 !important;
}

:is([data-testid="conversation-row-sidebar"], .agy-sidebar-row) .flex-col > * {
  margin-block: 0 !important;
}

/* 5. 项目分组标题与展开子代理行 */
[data-testid="project-header-container"] {
  min-height: var(--pt-sb-group-height) !important;
  padding-block: 1px !important;
  margin-top: var(--pt-sb-group-mt) !important;
  margin-bottom: 0 !important;
}

[data-testid="project-header"] {
  min-height: var(--pt-sb-group-height) !important;
  height: auto !important;
  padding-block: 2px !important;
  font-size: var(--pt-sb-group-size) !important;
  line-height: var(--pt-sb-title-lh) !important;
}

[data-testid="subagent-node"] {
  min-height: calc(var(--pt-sb-row-height) - 2px) !important;
  padding-block: 1px !important;
  font-size: var(--pt-sb-group-size) !important;
  line-height: var(--pt-sb-title-lh) !important;
}

/* 6. 列表容器行间距 */
[data-testid="conversation-list-sidebar"] :is(ul, ol, .flex-col) {
  row-gap: var(--pt-sb-row-gap) !important;
}
```

### 3. 创建 Windows 代理直启快捷方式（Windows 可选）

仅在当前为 Windows **且已确认启用 Powertools 代理**时执行：调用 `~/.gemini/config/plugins/agy-powertools/lib/launcher.mjs` 的 `createWindowsDirectLauncher()` 生成桌面直启快捷方式 **`Antigravity (Powertools).lnk`**，并运行 `scripts/launch-windows.mjs --dry-run` 核对启动参数中包含 `--remote-debugging-port=0` 与 `--proxy-server`（实际启动效果待下次冷启动验证）。

## 四、汇总与收尾指引

完成后向我汇总两个插件的安装路径、版本、`settings.json` 与 `custom.css` 状态及校验结果：

- 若第 1 步检测到与 `Agy Powertools` 内置代理冲突的第三方代理工具（如 `antigravity-proxy`、`antissh` 等）且我确认要切换过去，先核实相关文件与卸载脚本的真实归属，再给我一份退出 Antigravity（含托盘）后在外部终端执行的安全停用/卸载命令清单，由我自行确认执行。
- 提醒重启方式：若已生成桌面直启快捷方式 **`Antigravity (Powertools).lnk`**，退出后改用该快捷方式启动并开启新会话；否则使用原有入口重启即可（侧栏样式后续可在「Powertools → 设置 → 常规与外观 → 自定义样式 (CSS)」随时调整或关闭）。
