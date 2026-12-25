# AX-C01 · 底盘板 A1

[原生 A1 目录工程](native/AX-C01-A1/) · [历史 A0](native/AX-C01-A0/) · [七页矢量图](AX-C01-A1-SVG.zip) · [重新打开后的逐脚记录](readback-A1.json)

2026-12-24　**电气复核稿，禁止直接投板或接裸锂电池试机。** 基线为 `6cc35b0`。保留一节高倍率 18650、底盘 USB-C、充电座约 1.2 A 和七页原理图。未做 PCB、台架验证和独立签核。

[嘉立创专业版工程](AX-C01.epro2) · [七页原图与网络检索](AX-C01.html) · [逐位号 BOM](BOM.csv) · [逐脚网络](pins.csv) · [电气复核与台架计划](review-A1.md) · [原供电方案和预算](power-plan.md)

## 相对 A0 的修改

- 01 / 05　新增 Q4、R62、R63。U3 实际选中电梯时 U2 选 ISET1，选中 USB 时选 ISET2。新增 Q5、R64，R6 改上拉。**GPIO48 改为高有效 CHG_ALLOW**，复位默认禁止充电。旧的低有效控制逻辑不能复用。固件未接入前不会自动充电。
- 03　C39 给 C5V_ADC 增加 100 nF 滤波。不能用此回读判断负载开关开启前的升压输出是否稳定。
- 06　R39、R40 保持 0.27 Ω，各改为 1206、0.5 W、±1% 的 KDV12FR270ET。需核货源、焊盘和热降额。
- 输入选源与保护移到 05。放置脚本遇到越界会报错。检查脚本等页面就绪，遇到 DRC、网表或页序差异会返回失败。构建不再关闭同名窗口或清空已有目录。

| 页 | 功能 | 位号数 |
|---|---|---:|
| 01 | 电池保护与充电 | 22 |
| 02 | 升压与上身供电 | 25 |
| 03 | 欠压、电量检测与磁吸座 | 21 |
| 04 | 主控 | 11 |
| 05 | 输入选源、USB 与调试口 | 21 |
| 06 | 电机驱动与编码器 | 17 |
| 07 | 防跌落、红外与测距 | 26 |

嘉立创 EDA 专业版 4.1.140，半离线。原生目录工程关闭重开，DRC 0 错误、0 警告。143 个位号、488 个符号引脚、97 个网络，回读与 design.py 逐脚差异为 0。检查打包工程的记录格式另有 2 条警告，均为空白 PCB、Panel 缺省画布，7 页原理图无格式警告。未验证另一台机器导入。原生图按短线同名网络布置，密集标签请结合逐脚表查阅。BOM 保留接口占位行，不含实时库存。

## 重建与复核

启动桌面客户端，确认 `easyeda-pro doctor` 连接且版本一致，`easyeda-pro mode query` 为 `HALF_OFFLINE`。在本目录执行以下命令，每次生成都使用全新目录。原生导出的空白文档可能缺省 CANVAS，先核对格式报告。交付版已为七页补入原点 (0,0) 的画布记录并重新打开验证。

```sh
set -e
export AXC01_WORK="$(mktemp -d)"
python3 wip/design.py
python3 wip/build.py
python3 wip/check.py
python3 wip/export_review.py
python3 wip/preview.py "$AXC01_WORK/review"
easyeda-pro session close --session "$(cat "$AXC01_WORK/psid")" --destroy
python3 ../verify_interfaces.py
```

前五步的工程、日志和导出文件写在临时目录。最后一步校验仓库里已归档的接口清单。导入 .epro2 时另建工程。编辑电路请从 wip/design.py 开始，避免下一次生成覆盖修改。
