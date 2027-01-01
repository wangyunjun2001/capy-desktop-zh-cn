# capy-desktop-zh-cn

[![Release](https://img.shields.io/github/v/release/wangyunjun2001/capy-desktop-zh-cn)](https://github.com/wangyunjun2001/capy-desktop-zh-cn/releases)
[![Stars](https://img.shields.io/github/stars/wangyunjun2001/capy-desktop-zh-cn?style=social)](https://github.com/wangyunjun2001/capy-desktop-zh-cn/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

**Capy Desktop**（Scrapybara, Inc. / [capy.ai](https://capy.ai)）的非官方简体中文汉化方案（Windows），覆盖渲染层界面与 Electron 主进程原生菜单。

> 项目地址：<https://github.com/wangyunjun2001/capy-desktop-zh-cn> · 觉得有用欢迎点个 Star ⭐ 或分享给需要的朋友。

> ⚠️ **声明**：本项目为非官方社区本地化脚本，与 Scrapybara, Inc. / Capy 官方无任何隶属关系。仓库内**不包含任何 Capy 官方二进制文件、前端打包代码或受版权保护的资源**。

## 特性

- **2,491 条界面词条 + 71 条动态短语规则（v2.3）**：基于全站 40+ 页面（含设置 32 个子页、快捷键、用量图表、审计日志等）实际渲染内容采集校准，覆盖侧边栏、会话、Captain 小队、问题（Issues）、PR 审查、差异视图、自动化、探索、云盘、设置全部分类、外观/主题、通知、安全/通行密钥、组织、账单、设备配对与 Docks、云端凭据、API 密钥、快捷键等界面，并同步汉化窗口标题、按钮 `aria-label` / `title` / `placeholder` 与耗时单位。
- **主进程原生菜单与错误提示汉化（v2.1+）**：对 `app.asar` 主进程中的菜单/对话框文案及登录失败等错误提示做白名单精确替换（40 条菜单映射 + 10 条错误文案）。安装前自动备份 `app.asar.bak`，卸载时完整还原。
- **零侵入业务 JS**：不改写任何压缩业务 JS，仅在 `resources/renderer/_shell.html` 中引入一个同源脚本 `/zh-cn-i18n.js`（兼容应用自身的 `'self'` CSP 策略）。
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
正常会返回类似 `{ version: "2.3", translated: 120 }` 的对象。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `zh-cn-i18n.js` | DOM 层简体中文本地化脚本与词库（2,491 条词条 + 71 条动态规则 + 时钟单位本地化） |
| `extra-i18n.json` | v2.3 实测采集补充的 630 条词条源表（`merge_extra.py` 合并进 `zh-cn-i18n.js`） |
| `merge_extra.py` | 幂等合并 `extra-i18n.json` 与动态规则到 `zh-cn-i18n.js` |
| `main-i18n.json` | Electron 主进程菜单/对话框文案映射表（40 条） |
| `patch-asar.py` | `app.asar` 可逆汉化补丁（更新文件偏移与 ASAR integrity 哈希，支持 `--revert`） |
| `install.ps1` | Windows 一键安装脚本（自动备份 `_shell.html.bak`、`app.asar.bak` 并幂等注入） |
| `uninstall.ps1` | Windows 一键还原脚本 |
| `LICENSE` | MIT 许可证 |

## 参与贡献

欢迎提交 PR 或 Issue 补充漏翻词条、修正译文或适配新版本：
- 在 `extra-i18n.json` 中补充词条（键为原始英文 UI 字符串，值为简体中文译文），然后运行 `python merge_extra.py` 幂等合并进 `zh-cn-i18n.js`。
- 动态模式（如 `Actions for ...`、`Edit shortcut for ...`、时间/用量统计）可在 `merge_extra.py` 的 `EXTRA_REGEX_RULES` 中添加规则。
- 请勿提交任何 Capy 官方安装包、`_shell.html`、`_shell.html.bak`、`app.asar` 或提取自官方的完整源码文件。

## 常见问题

- **更新 Capy 后变回英文怎么办？**  
  官方自动更新会覆盖 `_shell.html`，重新运行 `install.ps1` 即可。
- **会不会影响代码、终端或 AI 对话内容？**  
  不会修改任何网络请求、代码文件、终端输出或 Markdown 正文；如遇到个别误翻，欢迎提 Issue 并附上截图或英文原文。
- **部分原生菜单（撤销/剪切/复制/粘贴等）仍是英文？**  
  这些条目由 Electron 的 `role` 机制按系统区域设置生成。v2.1 曾尝试借用其他应用的 `zh-CN.pak` + `--lang=zh-CN`，但该语言包与 Capy 内置 Electron 45.3.3 不完全兼容，会导致打开会话页时渲染进程崩溃；**v2.2 已移除此实验性改动**，只保留安全的白名单字符串替换。主进程补丁需要本机有 Python 3，缺失时会跳过并给出提示。若 `install.ps1` 未生效，请先彻底退出 Capy（含托盘图标）后重新运行。
- **修改 `app.asar` 安全吗？**  
  补丁只替换白名单中的 `label:` / `title:` 及登录错误提示等完整字符串字面量，并同步更新 ASAR 文件偏移、长度和 SHA-256 integrity 校验值；原始归档完整备份为 `resources/app.asar.bak`，`uninstall.ps1` 可一键还原。

## License

[MIT](./LICENSE)
