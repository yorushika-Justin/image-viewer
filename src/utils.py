"""
工具函数模块 - 纯Python，不依赖Qt
"""

import os
from typing import List, Tuple
import config


def is_supported_image(file_path: str) -> bool:
    """检查文件是否为支持的图片格式"""
    if not file_path:
        return False
    ext = os.path.splitext(file_path)[1].lower()
    return ext in config.SUPPORTED_FORMATS


def get_images_in_directory(directory: str) -> List[str]:
    """获取指定目录中的所有图片文件"""
    if not directory or not os.path.isdir(directory):
        return []
    
    images = []
    try:
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path) and is_supported_image(file_path):
                images.append(os.path.abspath(file_path))
        images.sort(key=lambda x: os.path.basename(x).lower())
    except Exception as e:
        print(f"get_images_in_directory error: {e}")
    
    return images


def clamp(value: float, min_value: float, max_value: float) -> float:
    """将数值限制在指定范围内"""
    return max(min_value, min(value, max_value))


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小为人类可读格式"""
    if size_bytes is None or size_bytes < 0:
        return "未知"
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
