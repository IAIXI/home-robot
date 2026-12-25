[![Home Robot · 从语音助手到桌面熊猫机器人的成长时间线](docs/images/panda-timeline.svg)](docs/timeline.md)

**Home Robot · 桌面熊猫机器人「艾克斯」** `开发中`　[项目时间线](docs/timeline.md) · [12 月 23 日图文纪要](docs/2026-12-23.md) · [磁互动演示](mechanical/concept/orbit/round-8/motions/preview.gif) · [历代外观图库](mechanical/concept/orbit/)

**2026-12-25 · [换电脑接续](docs/handoff.md) · [打样评审进度](docs/打样评审.md) · [底盘 A1](hardware/ax-01/AX-C01/) · [A2 保护与互锁评审稿](hardware/ax-01/AX-C01/AX-C01-A2/) · [五个可编辑模型](mechanical/concept/orbit/round-8/models/) · [三项运动仿真](mechanical/concept/orbit/round-8/sim/)**

三板原理图及接口已做逐脚核对。底盘安全逻辑只在主机上测试过。三板完整 PCB、生产文件、实测和独立签核尚未完成，暂不投板。

<table>
  <tr>
    <td rowspan="2" width="66%"><a href="mechanical/concept/orbit/round-8/cover.jpg"><img width="100%" src="mechanical/concept/orbit/round-8/cover.jpg" alt="艾克斯举掌叫梯：黑色上身、白色底盘、黑色三角履带与熊猫 X"></a></td>
    <td width="34%"><a href="mechanical/concept/orbit/round-8/lift.jpg"><img width="100%" src="mechanical/concept/orbit/round-8/lift.jpg" alt="艾克斯收臂搭乘竹节电梯"></a></td>
  </tr>
  <tr>
    <td><a href="mechanical/concept/orbit/round-8/exploded.jpg"><img width="100%" src="mechanical/concept/orbit/round-8/exploded.jpg" alt="布局 v0.2 分层拆解：头部、双臂、磁吸座、电池与履带"></a></td>
  </tr>
</table>

目标是做一台能对话、在桌面移动、举掌呼叫竹节电梯并回充的机器人。熊猫上身靠磁吸定位，取下后用平底圈独立摆放，接背面 Type-C 供电。

**2026-12-24 · [AX-H01 头板](hardware/ax-01/AX-H01/)完成 A1 电气修订，[AX-T01 胸板](hardware/ax-01/AX-T01/)完成 A0 原理图。** 头板新增舵机心跳保护和相机隔离；胸板负责双路选源、头板稳压和舵机许可。[内部布局 v0.2](docs/2026-12-23.md#layout)将整机模型高度降至约 164.9 mm。图为概念渲染，尚未打样。屏幕改按 2.8 英寸 IPS 评估，到货核对外框和排线后再做 PCB 布局。

## 工程入口

- [三板分工](hardware/ax-01/) · [原理图工程](hardware/ax-01/AX-H01/AX-H01.epro2) · [六页图纸 HTML](hardware/ax-01/AX-H01/AX-H01.html) · [BOM](hardware/ax-01/AX-H01/BOM.csv) · [内部布局 PDF](mechanical/concept/orbit/layout/N3-B-layout-v0.2.pdf)
- [系统架构 V2.0](docs/robot-system-design-v2.0.md) · [实战派参考板分析](hardware/szpi-esp32s3/analysis/) · [履带底盘](hardware/chassis/) · [电梯充电座](hardware/elevator-dock/)
- [控制指令校验与测试](server/) · [尺寸与下一步验证](docs/2026-12-23.md#check)
- [交接说明](docs/handoff.md)：当前进度、已定决定和下一步
- [从家庭助手到熊猫机器人的完整时间线](docs/timeline.md)收录早期计划、原型、采购模板和旧版图纸。旧文档里的“当前”仅指当时。
