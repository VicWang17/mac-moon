---
name: mac-moon
description: 在 Mac 上安装、迁移、检查或回滚“云阶”Rosé Pine Moon 桌面组合。适用于复刻这套 Kitty、Yazi、Zsh、OmniWM Niri、Wayline 半透明顶栏、应用首窗分配、VS Code 配色和可选 Codex 深色主题、工作区、Lake 灵动岛、微信和 Hi 角标、触控板手势和壁纸。单独询问某个工具时不要自动安装整套桌面。
---

# 云阶桌面

用这个目录中的脚本和资源恢复桌面。用户只要求检查或解释时，使用只读检查。用户明确要求部署时，在当前登录的普通用户会话完成下列流程。对用户指定的保留项使用相应选项，报告任何实际未完成的步骤。

## 迁移

1. 找到本文件所在目录，在该目录运行 `/bin/bash Install.command --plan`。先核对操作系统、冲突的窗口管理器、自定义路径、原有配置和用户指定的范围。若用户给的是 ZIP，请先完整解压。要在 Codex 中保留技能，可在解压目录运行 `/bin/bash Install.command --register-only`。这一步单独注册技能，不安装桌面软件。
2. 看到用户要求安装后，执行 `/bin/bash Install.command --apply`。脚本在写入前备份差异，自动补齐缺失的软件，并尝试启动 OmniWM。无需再运行其他主题安装器。若已有 SketchyBar、AeroSpace 或其他窗口管理器，先查它是如何启动的，经用户同意才停用冲突项。不要同时启用两个状态栏。
3. 按 [首次启动与验收](references/finish.md) 处理权限、跳过欢迎页预设、检查系统手势、通知和显示器。尽量用可用的系统界面工具完成普通操作。涉及隐私授权时明确范围并遵守宿主要求，身份验证交给用户本人。不要改写 TCC 数据库，也不要复制权限、聊天数据、登录项数据库或旧机器的凭据。
4. 用同样的选项执行 `/bin/bash Install.command --verify`。还要核对运行中的状态栏和手势，区分文件安装、系统授权和真实触控板验证。只有真实读到应用角标，才报告收到了未读数据。最后给出备份编号及尚需本人完成的动作。

## 范围和恢复

- 完整桌面面向运行 macOS 26 或以上的 Apple Silicon Mac。Intel 或旧系统可尝试 `--apply --terminal-only`，前提是 Homebrew 支持对应软件。
- 直接双击 `Install.command` 等同于 `--apply`。默认保留 Codex 的原有外观和白底。只有用户明确要求深色才加 `--codex-dark`。使用 `--no-app-themes` 保留应用主题，`--no-wallpaper` 保留壁纸，`--no-system` 跳过 Dock、菜单栏和系统手势，`--no-launch` 跳过启动应用。`--no-deps` 仅跳过软件依赖和应用启动；只部署文件时同时加 `--no-system --no-wallpaper`。不传安装选项的 Python 入口仅预览。
- 标准配置路径为 `~/.config` 和 `~/.zshrc`。非默认 ZDOTDIR、XDG_CONFIG_HOME、KITTY_CONFIG_DIRECTORY、YAZI_CONFIG_HOME 或 STARSHIP_CONFIG 需先确认实效路径。符号链接会触发保护，请合并至实际管理配置的仓库，保留原链接。
- `--restore` 恢复最近一次尚未还原的桌面改动，`--restore 备份编号` 精确指定一次操作。成功安装后的人工改动会保留并列出。恢复仅处理脚本管理的文件、偏好和可恢复的原壁纸。已安装软件、Oh My Zsh、授权、通知和手动操作的登录项保持不变。备份在 `~/Library/Application Support/MacMoon/backups/`，不要外发。
- 诊断时可用 `/bin/bash Install.command --apply --sandbox "$(mktemp -d)"` 模拟文件部署。此模式不装软件、不启动应用、不写系统偏好。资源来源及许可证见 [来源](references/credits.md)。
