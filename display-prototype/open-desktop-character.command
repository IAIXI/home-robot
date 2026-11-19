#!/bin/zsh
# 双击即可打开个人机器人显示原型
SCRIPT_DIR="${0:A:h}"
open "$SCRIPT_DIR/desktop-character.html"
printf '%s\n' '已打开桌面角色原型。'
printf '%s\n' '需要测试四面反射画面时，再打开 test-pattern.html。'
