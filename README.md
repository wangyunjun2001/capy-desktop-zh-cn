# capy-desktop-zh-cn

**Capy Desktop**（Scrapybara, Inc. / [capy.ai](https://capy.ai)）的非官方简体中文汉化方案（Windows），覆盖渲染层界面与 Electron 主进程原生菜单。

> ⚠️ **声明**：本项目为非官方社区本地化脚本，与 Scrapybara, Inc. / Capy 官方无任何隶属关系。仓库内**不包含任何 Capy 官方二进制文件、前端打包代码或受版权保护的资源**。

## 特性

- **1,800+ 条界面词条** + 动态短语规则，覆盖侧边栏、会话、Captains、问题（Issues）、PR 审查、差异视图、自动化、探索、云盘、记忆、设置、外观/主题、通知、安全/通行密钥、组织、账单、设备配对与 Docks、云端凭据、API 密钥、快捷键等常用界面。
- **原生菜单全汉化（v2.1 新增）**：对 `app.asar` 主进程中的菜单/对话框文案做白名单精确替换（文件、视图、窗口、偏好设置、检查更新、新建会话/标签页、缩放、历史、退出、崩溃/更新弹窗按钮等 38 条 53 处），并自动注入 `--lang=zh-CN` 与本机兼容的 Chromium `zh-CN.pak`，使 Electron `role` 菜单（撤销/剪切/复制/粘贴/关于等）一并中文。安装前自动备份 `app.asar.bak`，卸载时完整还原。
- **零侵入 DOM 翻译**：不改写 `app.asar` 或任何压缩业务 JS，仅在 `resources/renderer/_shell.html` 中引入一个同源脚本 `/zh-cn-i18n.js`（兼容应用自身的 `'self'` CSP 策略）。
- **智能跳过保护**：自动跳过 `<code>`、`<pre>`、编辑器（Monaco / CodeMirror / Shiki）、终端（xterm）、可编辑区域、`.prose` 正文、URL/路径、纯数字及品牌名，避免误伤代码、终端输出和对话内容。
- **可逆且幂等**：安装脚本会自动将原始 `_shell.html` 备份为 `_shell.html.bak`、原始 `app.asar` 备份为 `app.asar.bak`，卸载脚本可一键还原；重复运行安装不会重复注入。
- **匹配灵活**：支持剥离并本地化末尾标点（`...` / `…` / `:` / `?` / `!` / `.`）、多词/首字母大写大小写不敏感匹配，以及 `placeholder` / `title` / `aria-label` / `data-placeholder` / `aria-placeholder` 属性翻译。

## 适配版本

- 已在 **Capy Desktop v0.14.2 (Windows)** 上完成资源扫描与适配。
- 其他版本或后续更新通常也能工作，但官方自动更新后会覆盖 `_shell.html`，需要重新运行一次 `install.ps1`。

## 安装方法（Windows）

1. 下载或克隆本仓库到本地：
   ```powershell
   git clone https://github.com/wangyunjun2001/capy-desktop-zh-cn.git
   cd capy-desktop-zh-cn
   ```
2. **彻底退出 Capy Desktop**（注意关闭右下角系统托盘里的图标）。
3. 在 PowerShell 中运行安装脚本：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```
   如果 Capy 安装在自定义路径，可通过 `-CapyPath` 指定：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1 -CapyPath "D:\Apps\Capy"
   ```
4. 重新打开 Capy Desktop 即可看到中文界面。

## 卸载 / 恢复英文

### 一键彻底还原
```powershell
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
```
若使用自定义安装路径，同样可传入 `-CapyPath`。

### 临时禁用（无需卸载）
在 Capy Desktop 中按 `Ctrl+Shift+I` 打开开发者工具，在 Console 中执行：
```js
localStorage.setItem('capy-zh-disabled', '1'); location.reload();
```
恢复中文：
```js
localStorage.removeItem('capy-zh-disabled'); location.reload();
```

### 检查脚本是否生效
在开发者工具 Console 中输入：
```js
window.__CAPY_ZH_STATS__
```
正常会返回类似 `{ version: "2.1", translated: 120 }` 的对象。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `zh-cn-i18n.js` | DOM 层简体中文本地化脚本与词库（1,861 条词条 + 动态规则） |
| `main-i18n.json` | Electron 主进程菜单/对话框文案映射表（38 条） |
| `patch-asar.py` | `app.asar` 可逆汉化补丁（更新文件偏移与 ASAR integrity 哈希，支持 `--revert`） |
| `install.ps1` | Windows 一键安装脚本（自动备份 `_shell.html.bak`、`app.asar.bak` 并幂等注入） |
| `uninstall.ps1` | Windows 一键还原脚本 |
| `LICENSE` | MIT 许可证 |

## 参与贡献

欢迎提交 PR 或 Issue 补充漏翻词条、修正译文或适配新版本：
- 编辑 `zh-cn-i18n.js` 中的 `DICT` 对象（严格 JSON 格式，键为原始英文 UI 字符串，值为简体中文译文）。
- 请勿提交任何 Capy 官方安装包、`_shell.html`、`_shell.html.bak`、`app.asar` 或提取自官方的完整源码文件。

## 常见问题

- **更新 Capy 后变回英文怎么办？**  
  官方自动更新会覆盖 `_shell.html`，重新运行 `install.ps1` 即可。
- **会不会影响代码、终端或 AI 对话内容？**  
  不会修改任何网络请求、代码文件、终端输出或 Markdown 正文；如遇到个别误翻，欢迎提 Issue 并附上截图或英文原文。
- **原生菜单仍是英文怎么办？**  
  v2.1 起 `install.ps1` 会自动汉化 `app.asar` 主进程菜单并安装兼容的 `zh-CN.pak`。若仍为英文，请先彻底退出 Capy（含托盘图标）后重新运行 `install.ps1`；也可通过 `-ZhCnPak` 手动指定同版本 Chromium 的 `zh-CN.pak`。主进程补丁需要本机有 Python 3，缺失时会跳过并给出提示。
- **修改 `app.asar` 安全吗？**  
  补丁只替换白名单中的 `label:` / `title:` 字符串，并同步更新 ASAR 文件偏移、长度和 SHA-256 integrity 校验值；原始归档完整备份为 `resources/app.asar.bak`，`uninstall.ps1` 可一键还原。

## License

[MIT](./LICENSE)
