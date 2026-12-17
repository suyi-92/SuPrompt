# Antigravity 增强环境完整配置提示词

- **适用平台**：Windows / macOS / Linux（含 Windows 免 TUN 代理直启快捷方式）
- **核心组件**：`agy-fast` + `Agy Powertools`（不安装 `Obsidian Prism`）
- **最后更新**：2026-12-17

---

请帮我配置一套清爽稳定的 Antigravity 增强环境（仅安装 `agy-fast` 与 `Agy Powertools`，不安装 `Obsidian Prism`）。全程不要强制关闭或重启当前客户端，并保留我原有的其他插件、账号配置和聊天记录：

## 一、前置环境与旧组件检测

1. 检查本机 Node.js（需 `>= 22.13`）和 Git 环境。
2. 检查是否存在旧版 `antigravity-proxy`（检查 Antigravity 安装目录下的 `version.dll`、`config.json`、`antigravity-proxy.vsix` 及桌面/开始菜单的 `Antigravity (代理).lnk`）；若存在，读取并记录其当前代理地址与端口（如 `socks5://127.0.0.1:7890`），先不要删除，待第 4 步退出客户端后卸载。
3. 检查是否存在旧版 `obsidian-prism`（如 `~/.gemini/config/plugins/obsidian-prism`、`%LOCALAPPDATA%\obsidian-prism`、`~/obsidian-prism`），若有残留提示我一并清理（注意保留 `~/.gemini/antigravity/conversations_archive` 历史归档目录）。

## 二、按顺序安装两个插件（客户端内完成）

1. **安装 `agy-fast`**（https://github.com/INK-Q/agy-fast）：
   - 克隆或更新到 `~/.gemini/config/plugins/agy-fast`（若直连缓慢，仅在当前 git 命令临时走本机代理）。
   - 运行 `node ~/.gemini/config/plugins/agy-fast/scripts/install.mjs doctor` 校验，并确认插件已识别且启用。
2. **安装 `Agy Powertools`**（https://github.com/WhiteBr1ck/agy-powertools）：
   - 使用 `--depth 1` 浅克隆到临时目录，阅读 `README.md` 和 `docs/INSTALL_AGENT.md`，运行自带统一安装器：
     - Windows：`powershell -NoProfile -ExecutionPolicy Bypass -File ./install.ps1`
     - macOS / Linux：`sh ./install.sh`
   - 核对 `~/.gemini/config/plugins/agy-powertools/.agy-install.json` 版本号，确认插件已启用并清理临时目录。

## 三、写入 Powertools 精简配置、自定义侧栏样式并创建免闪退直启入口（Windows）

### 1. 合并写入 `settings.json`

将 `~/.gemini/antigravity/plugin_data/agy-powertools/settings.json` 按以下偏好合并写入（仅更新指定字段，保留其余默认值与已有配置）：

- **界面与外观**：`language: "zh-CN"`、`localizeHostUi: true`、`compact: true`、`customCssEnabled: true`、`customCssTheme: "default"`；关闭其余花哨外观与动效（`userBubbleTint`、`composerWorkingBeam`、`sidebarRunningBeam`、`composerQuotaHalo`、`titlebarQuickPanel` 均为 `false`）。
- **统计与底栏**：`contextRing: true`、`speedStats: true`、`composerQuota: true`、`composerQuotaWindow: "both"`（5 小时 + 周限额）、`timing: true`、`includeCliUsage: true`；关闭 `progress`、`progressOrb`、`overviewQuota`、`subagentTelemetry`、`turnMeta`、`toolDetails`。
- **会话与侧栏**：`autoCollapseMcpTools: true`（`autoCollapseMcpMode: "done"`）、`responseBranch: true`、`messageEdit: true`、`fileContextMenu: true`、`sshCommandPaste: true`、`sidebarFolderDrop: true`、`keepTurnOutline: true`、`keepOverviewOpen: true`、`taskbarBadge: true`；关闭 `efficientIO`（交由 `agy-fast` 负责，避免重复提示词）、`stageUpdates`、`pasteCollapse`、`composerGitBar`、`autoAllow`、`betaThinkingTranslate`、`externalSubagents`。
- **系统与网络**：`updateChannel: "stable"`、`autoCheckUpdates: true`、`autoInstallUpdates: false`、`contextLimit: 0`、`multiAccount: false`；若第 1 步检测到旧代理地址（或本机可用代理端口），同步设置 `proxyEnabled: true`、`proxyUrl: "<检测到的代理地址>"`、`proxyBypass: "localhost,127.0.0.1,::1"`。

### 2. 写入 `custom.css`（左侧栏紧凑 + 置顶单行 + 新建会话扁平化）

写入 `~/.gemini/antigravity/plugin_data/agy-powertools/custom.css`（若该文件已存在则先读取并保留用户原有规则），完整使用以下已验证规则：

```css
/* ==========================================================================
   左侧边栏与会话列表紧凑排版（热重载生效，更新插件不覆盖）
   如需临时关闭：Powertools → 设置 → 常规与外观 → 关闭「自定义样式 (CSS)」
   ========================================================================== */

/* 快捷微调参数（改数字保存后约 4 秒自动热重载，无需重启） */
:root {
  --pt-sb-nav-height: 25px;     /* 顶部导航项高度（新建会话 / 自动化 / 插件 / Powertools） */
  --pt-sb-row-height: 22px;     /* 会话行最小高度（更密改 22px，更松改 28px） */
  --pt-sb-row-py: 4px;          /* 会话行上下内边距（更密改 1px，更松改 4px） */
  --pt-sb-row-gap: 0px;         /* 相邻会话行间距（更密改 0px，更松改 2px） */
  --pt-sb-title-size: 13px;     /* 会话标题字号（更小改 12px，更大改 13.5px） */
  --pt-sb-title-lh: 1.25;       /* 会话标题行高（更密改 1.15，更松改 1.35） */
  --pt-sb-group-height: 23px;   /* 项目分组头高度（如 MMWX · This computer） */
  --pt-sb-group-size: 12px;     /* 项目分组头字号 */
  --pt-sb-group-mt: 4px;        /* 不同项目分组之间的上间距（更密改 2px，更松改 8px） */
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
      （精准避开右侧快捷键 Ctrl+1、时间戳 1h、状态标记与悬停操作栏） */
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

### 3. 创建 Windows 免闪退直启快捷方式

若为 Windows 且开启了免 TUN 代理：调用 `~/.gemini/config/plugins/agy-powertools/lib/launcher.mjs` 的 `createWindowsDirectLauncher()` 生成桌面直启快捷方式 **`Antigravity (Powertools).lnk`**，并运行 `scripts/launch-windows.mjs --dry-run` 验证已同时包含 `--remote-debugging-port=0` 与 `--proxy-server`，彻底避免冷启动闪退重启。

## 四、汇总与收尾指引

完成后向我汇总两个插件的路径、版本、`custom.css` 状态与验证结果：

- 若第 1 步检测到 `antigravity-proxy`，给我一段外部终端命令（引导我先彻底退出 Antigravity 含托盘后执行：`install-windows.ps1 -Mode Uninstall -NoPause` 移除代理快捷方式与 `version.dll`，并删除残留 `config.json` 和 `antigravity-proxy.vsix`）。
- 最后提醒我退出后改用桌面新生成的 **`Antigravity (Powertools).lnk`**（macOS/Linux 用常规入口）重启并开启新会话（首次免 TUN 代理冷启动若偶发连不上，可临时开系统代理/TUN 测通后再关闭；侧栏密度后续可直接在「Powertools → 设置 → 常规与外观 → 自定义样式 (CSS)」热调整或一键关闭）。
