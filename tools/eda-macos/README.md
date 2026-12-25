# macOS 可选的嘉立创 EDA 命令行入口

嘉立创 EDA 专业版 4.1.140，半离线模式。正常终端可以使用系统安装的 `easyeda-pro`。本目录的同名脚本供无法启动图形程序的 Codex 环境使用。它调用应用自带的 Node 命令行，需要先打开桌面客户端，并且只运行一个实例。它不会修改全局 shell 配置。

从仓库根目录运行以下命令，即可在本次终端会话中启用这个入口。

```sh
export PATH="$PWD/tools/eda-macos:$PATH"
easyeda-pro doctor
easyeda-pro mode query
```

检查 `connected` 和 `versionMatch` 均为 `true`，运行模式为 `HALF_OFFLINE`。本入口使用客户端内置的 cli-node.js，升级后需要重新验证。

## 原理图验证记录

2026-12-24，仓库 main 分支，提交 `6cc35b026905f8775dcf18a921773fb2fa7d5759`。使用仓库原版 design.py、build.py 和 check.py 生成并检查。重新打开工程后等待七页全部加载完成，再次运行 check.py，两次结果相同。

| 检查项 | 结果 |
| --- | --- |
| 七页放置数量（按页序） | 31、25、20、11、17、7、26，各页无放置错误 |
| 原理图 DRC | 0 错误，0 警告 |
| 网表 | 137 个位号，474 个引脚，95 个网络 |
| 对照 design.py | 逐脚差异 0 |
| 底盘 J5 与胸板 J2 | 1 至 7 针网络同名。第 8 针底盘为 PRESENT_N，胸板接地，符合在位检测设计。实物配合方向待核。 |

这是 A0 的历史检查记录。[A1 当前版本与再生成方法](../../hardware/ax-01/AX-C01/)已改为使用全新工作目录，保留已有工程。原生 A0 和 A1 放在 [native](../../hardware/ax-01/AX-C01/native/) 中。换电脑后优先使用官方命令行。此备用入口只适用于安装目录与脚本一致的 Mac，需已安装 Node.js。
