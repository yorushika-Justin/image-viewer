"""
配置文件模块
"""
import os
import json

# 窗口配置
DEFAULT_WIDTH = 1200
DEFAULT_HEIGHT = 800
MIN_WIDTH = 800
MIN_HEIGHT = 600
WINDOW_TITLE = "图片查看器"

# 缩放配置
MIN_SCALE = 0.05
MAX_SCALE = 20.0
ZOOM_FACTOR = 1.1

# 图片格式配置
SUPPORTED_FORMATS = [
    '.jpg', '.jpeg', '.png', '.bmp', '.gif',
    '.tiff', '.tif', '.webp', '.ico', '.svg'
]

# 性能配置
MAX_CACHE_SIZE = 10

# UI颜色配置 - 纯黑主题
COLORS = {
    'bg_dark': '#000000',      # 纯黑背景
    'bg_medium': '#0a0a0a',    # 近黑工具栏
    'bg_light': '#1a1a1a',     # 按钮背景
    'accent': '#00a8e8',       # 亮蓝强调色
    'accent_hover': '#0077b6', # 悬停蓝色
    'text': '#ffffff',         # 白色文字
    'text_dim': '#888888',     # 灰色文字
    'border': '#333333',       # 深灰边框
    'warning': '#ff6b6b',      # 警告红色
}

# 尺寸配置
SIZES = {
    'toolbar_height': 40,
    'statusbar_height': 26,
    'button_width': 80,
    'button_height': 26,
}

# 自动播放默认配置
AUTOPLAY = {
    'enabled': False,
    'interval_ms': 3000,  # 默认3秒
    'min_interval_ms': 500,   # 最小0.5秒
    'max_interval_ms': 30000, # 最大30秒
}

# 配置文件路径
CONFIG_FILE = os.path.join(os.path.expanduser('~'), '.image_viewer_config.json')

# 全局设置缓存
_settings = {}

def load_settings():
    """加载设置"""
    global _settings
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                _settings = json.load(f)
        except Exception as e:
            print(f"加载设置失败: {e}")
            _settings = {}
    return _settings

def save_settings(settings):
    """保存设置"""
    global _settings
    _settings = settings
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"保存设置失败: {e}")

def get_last_folder():
    """获取上次打开的文件夹"""
    return _settings.get('last_folder', '')

def set_last_folder(folder_path):
    """设置上次打开的文件夹"""
    _settings['last_folder'] = folder_path
    save_settings(_settings)

# 初始化加载设置
load_settings()
