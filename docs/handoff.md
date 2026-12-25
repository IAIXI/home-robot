# 交接说明（2026-12-25）

首版目标包含三板完整 PCB 布线、板级 DRC、生产文件复核及履带、双臂、电梯仿真。**尚未满足投板条件。** 当前检查点已保存三板原理图、装配模型、第一版运动学仿真和主机安全测试。工程进度以本页及[评审表](打样评审.md)为准。

## 换电脑接续

新电脑需要已获此仓库权限的 GitHub SSH 账号。首次获取运行下方命令，已有仓库先核对本地修改，在干净的 main 分支执行 `git pull --ff-only`。

```sh
git clone git@github.com:IAIXI/home-robot.git
cd home-robot
./tools/check_ax01.sh
```

- 本地回归需要 POSIX shell、Python 3.9+ 和 C++17 编译器。macOS 需装命令行开发工具。此步骤不需要 EDA 或电机。对照[保存的回归结果](../mechanical/concept/orbit/round-8/sim/regression.txt)检查数值，耗时允许变化。
- 原理图使用嘉立创 EDA 专业版 4.1.128 以上，本次验证 4.1.140。设为半离线，确认 `easyeda-pro doctor` 已连接且版本一致，`easyeda-pro mode query` 返回 HALF_OFFLINE。另有 [macOS 备用入口](../tools/eda-macos/)。
- [A1 原生工程](../hardware/ax-01/AX-C01/native/AX-C01-A1/)须保留整个目录，打开其中的 AX-C01-A1.eprj3。也可将 [A1 单文件](../hardware/ax-01/AX-C01/AX-C01.epro2)作为新项目导入。[A0 原生工程](../hardware/ax-01/AX-C01/native/AX-C01-A0/)作为历史对照。下一版另存 A2，保留 A0 和 A1。
- Blender 4.5 LTS 打开[待机模型](../mechanical/concept/orbit/round-8/models/AX-01-idle.blend)，同目录另有举掌、捧脸、背包、抱笋。直接在本地浏览器打开[离线仿真 HTML](../mechanical/concept/orbit/round-8/sim/AX-01-motion.html)。GitHub 文件预览不运行仿真。
- 接续时先处理[底盘过流、双路输入、掉电与独立停车](../hardware/ax-01/AX-C01/review-A1.md)。再核对[底面触点](../hardware/ax-01/pcb/)和板框。仿真改用居中停车方案，旧顶针不能直接沿用。电梯收臂、限位和防坠尚未实测。无需等候实物即可并行核对三板布局边界和控制策略。
- 本聊天的持续目标不会随 Git 仓库迁移。新会话可直接要求助手阅读本页和评审表，按未完成项继续，保留基线，不下单、不接电、不操控硬件。

## 进度

| 部分 | 状态 | 入口 |
|---|---|---|
| 外观 N3-B | 外观复核 v0.3，内部仍为占位 | [round-8](../mechanical/concept/orbit/round-8/) |
| 头板 AX-H01 | 原理图 A1，DRC 通过，未布局 | [AX-H01](../hardware/ax-01/AX-H01/) |
| 胸板 AX-T01 | 原理图 A0，DRC 通过，未布局 | [AX-T01](../hardware/ax-01/AX-T01/) |
| 底盘板 AX-C01 | A1 已导出，电源和停车保护待复核 | [AX-C01](../hardware/ax-01/AX-C01/) |
| 电梯 | 已有往返仿真，停位与翻板待定版 | [elevator-dock](../hardware/elevator-dock/) |
| 固件 | 底盘安全策略主机测试已通过，未接硬件 | [安全策略](../firmware/chassis/) |

都没有打样，也没有通电。

## 已定的决定

- **屏幕**：不用 ET032QV02-T，它是 TN 常白屏。国内常见的 3.2 英寸 IPS 外框 55.04 × 77.70 mm，放不进 94 × 68 mm 头壳，所以改按 2.8 英寸 IPS（外框 50.0 × 69.2 mm）评估。面包板阶段先买全动电子 MSP2833。详见[屏幕对比](notes/2026-12-24-screen-candidates.md)。
- **胸板**：TPS2121 选源，底盘优先；TPS63070 单独给头板稳压；五颗绿色单色 LED；UART 和 STOP_N 加掉电隔离。
- **底盘供电**：一节高倍率 18650（3000 mAh，持续放电 ≥10 A），ETA6003 电梯档约 1.21 A、USB 档约 0.50 A，GPIO48 高有效许可，默认禁止充电，TPS61088 升压后经 TPS22965 送出 C_5V。底盘保留 USB-C。电池低于 3.5 V 禁止舵机动作，低于 3.4 V 回电梯充电。详见[供电方案](../hardware/ax-01/AX-C01/power-plan.md)。
- **底盘约束**：C_5V 不早于底盘 3.3 V 有效，关机时先撤 C_5V；掉电时 I/O 保持高阻；RX、PRESENT_N 本地上拉，STOP_N 本地下拉。
- **采购**：优先国内货源，立创商城加淘宝。参考价见[价格表](notes/2026-12-24-prices.md)。

## 下一步

1. 核对候选屏外框、排线和背光。面包板模块与裸屏分开评估，先推进不依赖实物的 PCB 工作。
2. 先解决 [AX-C01 的保护、供电和停车风险](../hardware/ax-01/AX-C01/review-A1.md)，安排独立评审。按[装配复核 v0.3](../mechanical/concept/orbit/round-8/复核记录.md)验证进站偏航和舵机实物。
3. 定版前复查以下物料的库存与替代方案，未获许可不采购。TXU0102DCUR、FNR5040S1R5MT、TPS61088RHLR。

## 工作方式

- 本聊天已按用户要求在 Codex 继续工程复核与设计。
- 未经用户明确同意，不提交、不推送。
- 原理图用嘉立创 EDA 专业版命令行 `easyeda-pro` 生成和检查，要求 4.1.128 或更高，半离线模式。
- 面包板现有：ESP32-S3-DevKitC-1 兼容板（N16R8）、INMP441 麦克风、MAX98357A 功放加扬声器。
