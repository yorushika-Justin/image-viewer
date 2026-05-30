# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 Python + PyQt5 的本地图片查看器，支持缩放、拖动、左右区域分割导航、自动播放等功能，最终打包为 Windows 可执行文件 (.exe)。

**版本**: v4.2

## 开发命令

### 运行程序
```bash
python src/main.py [图片路径或文件夹路径]
```

### 打包 exe
```bash
python build.py
```
打包输出: `dist/图片查看器.exe`，同时会复制一份到根目录 `图片查看器.exe`

### 注意事项
- `hidden_imports` 必须使用 `src.xxx` 格式（包含包前缀），否则打包后无法正常运行
- `event_handler.py` 需要 `import os` 用于路径处理

## 代码架构

### 源码结构 (`src/`)

```
src/
├── main.py           # 程序入口，处理高DPI支持和PyInstaller路径问题
├── viewer.py         # 主窗口和UI组件（ImageWidget、ToastLabel、AutoplayDialog、MainWindow）
├── image_manager.py # 图片加载与管理（ImageLoader QThread、ImageManager）
├── event_handler.py  # 事件处理（鼠标拖动、滚轮缩放、键盘快捷键）
├── config.py         # 配置模块（窗口配置、颜色主题、设置持久化）
└── utils.py          # 工具函数（图片格式检查、目录扫描等）
```

### 核心设计模式

- **观察者模式**: ImageManager 通过 pyqtSignal 与 UI 通信（current_changed、error_occurred、at_first_image、at_last_image、autoplay_finished）
- **策略模式**: EventHandler 独立处理所有用户交互事件
- **异步加载**: ImageLoader 继承 QThread，在后台线程加载图片避免 UI 阻塞
- **LRU 缓存**: ImageManager 维护最多 10 张图片的缓存

### 关键实现

1. **从中心缩放** (`viewer.py:175`): `zoom_from_center()` 保持鼠标下的图片坐标不变
2. **左右区域分割导航** (`event_handler.py`): 左半区右键=上一张，右半区右键=下一张
3. **设置持久化** (`config.py:58`): 配置存储在用户目录 `~/.image_viewer_config.json`

## UI 配置

### 纯黑主题配色 (`config.py`)

```
背景: #000000 (纯黑)
强调色: #00a8e8 (亮蓝)
文字: #ffffff (白色)
```

### 支持图片格式

```
.jpg, .jpeg, .png, .bmp, .gif, .tiff, .tif, .webp, .ico
```

### 快捷键

| 按键 | 功能 |
|------|------|
| `←` / `→` | 上一张 / 下一张 |
| `Home` / `End` | 第一张 / 最后一张 |
| `Space` | 自动播放 |
| `R` | 重置缩放 |
| `F` | 全屏切换 |
| `Delete` | 删除当前图片 |
| `Esc` | 退出 |

## 依赖

- Python 3.x
- PyQt5
- PyInstaller（仅打包时需要）