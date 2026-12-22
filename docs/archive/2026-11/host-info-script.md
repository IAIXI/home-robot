# 现场信息采集脚本

脚本位置：[`tools/collect-host-info.zsh`](../../../tools/collect-host-info.zsh)

## 用法

在 Mac mini 上打开终端执行：

```bash
cd ~/Documents/bot_pro/personal-robot/tools
chmod +x collect-host-info.zsh
./collect-host-info.zsh ~/Desktop/personal-robot-host-check.txt
```

如果项目目录不在 `~/Documents/bot_pro/personal-robot`，直接使用脚本的实际路径：

```bash
/path/to/collect-host-info.zsh ~/Desktop/personal-robot-host-check.txt
```

## 采集内容

- Mac 型号、芯片、内存和序列号摘要；
- 默认网卡和网关；
- 本机 IPv4 地址；
- 当前串口列表；
- USB 设备列表。

脚本只读系统信息，不安装软件、不修改网络、不烧录开发板，也不读取 API Key。

## 使用时机

先不连接开发板运行一次，记录“连接前串口”；再只用 USB 连接开发板运行一次，记录“连接后串口”；拔出开发板后再运行一次，确认目标串口消失。

请把输出文件中的相关内容发回，不要公开无关的序列号或个人网络信息。
