# 机器人控制协议 V0.1

> 用于 Mac mini 服务端与 ESP32-S3 之间的控制。阶段 1 先用 USB 串口验证相同的命令语义，阶段 6 再换成 Wi-Fi。

## 设计原则

1. 所有运动命令都必须有超时；
2. 网络断开或心跳超时，机器人必须停止；
3. 每条命令有唯一序号，服务端能判断是否执行成功；
4. ESP32 不执行未知命令；
5. 运动速度和距离由固件限制上限；
6. 停止命令优先级高于普通运动命令。

## 消息格式

### 服务端到机器人

```json
{
  "version": 1,
  "seq": 42,
  "type": "command",
  "command": "move_forward",
  "args": {"distance_cm": 30, "speed_pct": 25},
  "timeout_ms": 5000
}
```

### 机器人到服务端：接受

```json
{
  "version": 1,
  "seq": 42,
  "type": "ack",
  "accepted": true,
  "state": "moving"
}
```

### 机器人到服务端：完成

```json
{
  "version": 1,
  "seq": 42,
  "type": "result",
  "ok": true,
  "state": "idle",
  "distance_cm": 29.4
}
```

### 机器人到服务端：错误

```json
{
  "version": 1,
  "seq": 42,
  "type": "result",
  "ok": false,
  "error_code": "OBSTACLE",
  "message": "front sensor blocked",
  "state": "stopped"
}
```

## 第一批命令

| 命令 | 参数 | 说明 |
|---|---|---|
| `stop` | 无 | 立即停止，清空运动队列 |
| `move_forward` | `distance_cm`, `speed_pct` | 前进指定距离 |
| `move_backward` | `distance_cm`, `speed_pct` | 后退指定距离 |
| `turn_left` | `angle_deg`, `speed_pct` | 原地左转 |
| `turn_right` | `angle_deg`, `speed_pct` | 原地右转 |
| `get_state` | 无 | 查询状态、电量和传感器 |
| `ping` | 无 | 心跳 |

## 固件限制

第一版建议限制：

```text
speed_pct：5～30
单次距离：不超过 100cm
单次角度：不超过 180°
无效参数：拒绝执行
运动超时：自动 stop
心跳丢失：超过 2 秒自动 stop
```

具体数值要在底盘、地面和电机电流测试后调整。

## 状态机

```text
boot
  ↓
idle ←──────────────┐
  ↓                 │
accept_command      │
  ↓                 │
 moving ──完成──────┘
  │
  ├─ stop → stopped → idle
  ├─ timeout → stopped → idle
  ├─ obstacle → stopped → idle
  ├─ disconnect → stopped → idle
  └─ low_battery → stopped → dock_required
```

## USB 串口阶段

阶段 1 不需要实现完整 JSON，可以先支持：

```text
F 30 25
B 30 25
L 90 20
R 90 20
S
P
```

但固件内部应保持和上面的命令语义一致，后续才能无痛切换为 Wi-Fi/MCP。
