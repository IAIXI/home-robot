#!/bin/zsh
# 个人机器人：回家后主机与开发板信息采集
# 只读取信息，不安装软件、不修改网络、不烧录设备。

set -u

OUT="${1:-robot-host-check-$(date +%Y%m%d-%H%M%S).txt}"

{
  echo "# 个人机器人现场检查"
  echo "# 时间：$(date '+%Y-%m-%d %H:%M:%S %Z')"
  echo
  echo "## 硬件信息"
  system_profiler SPHardwareDataType 2>/dev/null | grep -E 'Model Name|Model Identifier|Chip|Memory|Serial Number' || true
  echo
  echo "## 默认网络接口"
  route get default 2>/dev/null | grep -E 'interface|gateway' || true
  echo
  echo "## 本机 IPv4 地址"
  ifconfig 2>/dev/null | grep -E '^[a-z0-9]+:|inet ' || true
  echo
  echo "## 连接前/当前串口"
  ls -l /dev/cu.* 2>/dev/null || true
  echo
  echo "## USB 设备"
  system_profiler SPUSBDataType 2>/dev/null || true
} | tee "$OUT"

echo
printf '检查结果已保存到：%s\n' "$OUT"
printf '%s\n' '注意：本脚本只采集信息，不会显示或读取 API Key。'
