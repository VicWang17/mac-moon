# Mac 美化 Skill

用 Codex 一键配置 Rosé Pine Moon 风格的 Mac 桌面，包含半透明终端、平铺窗口、可点击的工作区、微信和 Hi 未读角标，以及配套壁纸。

![云阶壁纸](assets/cloud-steps.png)

## 使用方法

建议使用搭载 Apple 芯片、运行 macOS 26 或更高版本的 Mac。

下载并解压仓库，在仓库目录中运行以下命令注册 Skill。

```bash
/bin/bash Install.command --register-only
```

然后在 Codex 新对话中发送下面这句话。

> 用 $mac-moon 美化我的 Mac，先检查并备份现有配置，再安装。

首次使用时，按提示完成系统授权。默认保留 Codex 原有外观。

## 恢复

在仓库目录中运行 `/bin/bash Install.command --restore`，还原最近一次桌面配置。已安装的软件和系统授权会保留。
