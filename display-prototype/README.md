# 反射显示测试画面

这是一个不依赖任何库的浏览器测试页，用来验证黑底、四方向画面和透明反射片效果。

## 一键打开

双击 `open-desktop-character.command`，或在终端执行：

```bash
./open-desktop-character.command
```

如果 macOS 第一次阻止运行，在 Finder 中右键该文件，选择“打开”。


文件：`desktop-character.html`

打开：

```bash
open desktop-character.html
```

它提供一个不依赖外部库的 D1 占位角色窗口：

- 待机、开心、疑惑、说话状态；
- 文字输入；
- 浏览器系统语音朗读；
- 后续可替换为 VRM/GLB 3D 人物。


直接双击 `test-pattern.html`，或在终端执行：

```bash
open test-pattern.html
```

浏览器打开后按全屏键：

```text
macOS：Control + Command + F
```

## 使用方式

1. 先不用透明片，观察四个方向画面是否正常；
2. 将透明四面结构放到屏幕上方；
3. 观察人物占位图是否像悬浮在中间；
4. 调整屏幕亮度、室内灯光和透明片角度；
5. 记录最清晰的观察距离和角度。

## 限制

当前画面是“人物占位图”，不是最终 3D 人物。它只用于验证：

- 黑色背景是否足够暗；
- 四方向排版是否正确；
- 反射片是否产生明显重影；
- 屏幕亮度是否足够。

后续拿到 VRM、GLB 或 FBX 人物模型后，再替换为真正的 3D 渲染画面。
