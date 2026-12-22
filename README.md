# 个人机器人项目

当前阶段：T0——履带方案冻结与硬件盘点

## 目录

- `docs/`：计划、接线、测试和参数记录
- `firmware/`：ESP32-S3 固件
- `hardware/`：原理图、BOM、PCB
- `server/`：Mac mini 服务端
- `mcp/`：机器人工具接口
- `mechanical/`：底盘、充电桩和外壳

## 当前入口

**整体方案（2026-12-21 起以此为准）**：[`docs/robot-system-design-v2.0.md`](docs/robot-system-design-v2.0.md)——桌面履带机器人 + 屏幕表情 + 摄像头 + 电梯充电座。下面列出的 T0 文档里关于尺寸、屏幕、电池、回充的旧设定已被它取代。

**方案演进记录**：[`docs/design-decisions-2026-12.md`](docs/design-decisions-2026-12.md)——每一步讨论的选项、决定和原因，包括被推翻的方案。

请先填写 [`docs/hardware-inventory.md`](docs/hardware-inventory.md)，确认现有开发板和工具，再决定第一批采购。

当前操作说明：

- [`docs/step-0.1-hardware-check.md`](docs/step-0.1-hardware-check.md)：确认开发板与现有物料
- [`docs/step-0.2-usb-identification.md`](docs/step-0.2-usb-identification.md)：连接电脑识别开发板
- [`docs/step-0.3-connection-result.md`](docs/step-0.3-connection-result.md)：当前连接检查记录
- [`docs/step-0.4-home-initialization.md`](docs/step-0.4-home-initialization.md)：回家后的现场初始化
- [`docs/step-0.5-before-going-home.md`](docs/step-0.5-before-going-home.md)：回家前准备清单
- [`docs/home-execution-card.md`](docs/home-execution-card.md)：回家后现场执行卡
- [`docs/current-handoff.md`](docs/current-handoff.md)：当前状态与下一次交接
- [`docs/display-first-roadmap-v1.1.md`](docs/display-first-roadmap-v1.1.md)：已归档的显示路线记录
- [`docs/tracked-robot-roadmap-v1.2.md`](docs/tracked-robot-roadmap-v1.2.md)：当前履带机器人主路线
- [`docs/t0-tracked-sizing-card.md`](docs/t0-tracked-sizing-card.md)：T0 履带方案确认卡
- [`docs/t0-tracked-chassis-selection-guide.md`](docs/t0-tracked-chassis-selection-guide.md)：履带底盘选型指南
- [`docs/t0-tracked-bom-template.md`](docs/t0-tracked-bom-template.md)：履带实验采购表模板
- [`docs/t0-default-profile-proposal.md`](docs/t0-default-profile-proposal.md)：T0 默认方案提案
- [`docs/t0-chassis-candidate-review.md`](docs/t0-chassis-candidate-review.md)：履带底盘候选审核表
- [`docs/t0-seller-parameter-request.md`](docs/t0-seller-parameter-request.md)：发给卖家的参数确认消息
- [`docs/t0-chassis-scoring-rubric.md`](docs/t0-chassis-scoring-rubric.md)：候选底盘审核评分规则
- [`docs/t0-purchase-collaboration-flow.md`](docs/t0-purchase-collaboration-flow.md)：机器人采购协作流程
- [`docs/t0-candidate-data-capture.md`](docs/t0-candidate-data-capture.md)：候选商品参数收集器
- [`docs/t0-review-result-template.md`](docs/t0-review-result-template.md)：候选商品审核结果模板
- [`docs/t0-next-action.md`](docs/t0-next-action.md)：T0 当前待办与采购入口
- [`docs/current-acceptance.md`](docs/current-acceptance.md)：当前版本验收记录
- [`docs/t1-tracked-arrival-safety-check.md`](docs/t1-tracked-arrival-safety-check.md)：履带到货安全检查
- [`docs/hardware-beginner-guide.md`](docs/hardware-beginner-guide.md)：硬件新手入门
- [`docs/host-info-script.md`](docs/host-info-script.md)：现场信息采集脚本说明
- [`docs/phase-1-motor-test-plan.md`](docs/phase-1-motor-test-plan.md)：阶段 1 电机实验台测试计划
- [`docs/progress-log.md`](docs/progress-log.md)：项目进度日志
- [`docs/hardware-inventory-reply-template.md`](docs/hardware-inventory-reply-template.md)：硬件盘点回传模板
- [`docs/robot-control-protocol-v0.1.md`](docs/robot-control-protocol-v0.1.md)：机器人控制协议草案
- [`docs/firmware-architecture-v0.1.md`](docs/firmware-architecture-v0.1.md)：ESP32 固件架构蓝图

整体计划：[`../个人机器人整体开发计划.md`](../个人机器人整体开发计划.md)
