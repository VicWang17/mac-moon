# Mac 美化 Skill

用 Codex 一键配置 Rosé Pine Moon 风格的 Mac 桌面，包含 Kitty 终端、平铺窗口、可点击的工作区和微信未读角标。

Kitty 普通窗口和下拉终端都使用不透明背景。普通窗口隐藏标题栏，保留圆角和 8 点内边距。

工作区 1 使用 Hyprland Dwindle。单个平铺窗口居中显示，最大尺寸为 1280 × 1080 点。在 1512 点宽的屏幕上，左右各留约 116 点。打开第二个平铺窗口后自动分屏，窗口间距为 8 点，外边距为 10 点。工作区 2–9 继续使用 Niri 滚动布局。

默认保留当前壁纸。若 AI 支持图像编辑或生成，可选择将原壁纸扁平化，或按当前主题配色生成新壁纸。先看预览，满意后再换。

## 使用方法

建议使用搭载 Apple 芯片、运行 macOS 26 或更高版本的 Mac。

下载并解压仓库，在仓库目录中运行以下命令注册 Skill。

```bash
/bin/bash Install.command --register-only
```

然后在 Codex 新对话中发送下面这句话。

> 用 $mac-moon 美化我的 Mac，先检查并备份现有配置，再安装。

**Hi 可选，首次安装默认关闭。** 需要时告诉 Codex「同时启用 Hi 未读角标，首个窗口放到工作区 3」。手动部署可用 `/bin/bash Install.command --apply --with-hi`。再次安装时保留已启用的 Hi，改用 `--no-hi` 可关闭。两种选项均不安装 Hi 客户端。

首次使用时，按提示完成系统授权。默认保留 Codex 原有外观。

## 可选像素顶栏

首次安装默认使用 Wayline 经典半透明顶栏。喜欢像素风，可以对 Codex 说「用 $mac-moon 安装 Moon Arcade 像素顶栏」。它使用深紫色悬浮面板、暖黄色高亮和像素数字，保留应用原图标、工作区切换、未读角标和刘海音乐控制。

完整安装时加 `--bar-theme pixel`，可同时加 `--with-hi`。以后更新会沿用已选主题。像素字体随包提供，仅顶栏使用。

已装云阶时，可以单独换顶栏，保留终端、手势、应用分配和 Hi 设置。

```bash
# 换成像素风
/bin/bash Install.command --apply --bar-only --bar-theme pixel
# 切回经典
/bin/bash Install.command --apply --bar-only --bar-theme classic
```

## 恢复

在仓库目录中运行 `/bin/bash Install.command --restore`，还原最近一次桌面配置。已安装的软件和系统授权会保留。
