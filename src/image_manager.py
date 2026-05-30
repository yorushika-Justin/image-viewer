"""
图片加载与管理模块
"""

import os
from PyQt5.QtCore import QObject, pyqtSignal, QThread, QTimer
from PyQt5.QtGui import QPixmap

import config
import utils


class ImageLoader(QThread):
    """图片加载线程"""
    loaded = pyqtSignal(str, QPixmap)
    failed = pyqtSignal(str)
    
    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path
        
    def run(self):
        try:
            if not os.path.exists(self.file_path):
                print(f"File not found: {self.file_path}")
                self.failed.emit(self.file_path)
                return
            
            pixmap = QPixmap(self.file_path)
            
            if pixmap.isNull():
                print(f"Failed to load image: {self.file_path}")
                self.failed.emit(self.file_path)
            else:
                self.loaded.emit(self.file_path, pixmap)
        except Exception as e:
            print(f"Error loading image {self.file_path}: {e}")
            self.failed.emit(self.file_path)


class ImageManager(QObject):
    """图片管理器"""
    current_changed = pyqtSignal(str, QPixmap)
    list_changed = pyqtSignal(int)
    error_occurred = pyqtSignal(str)
    # 新增信号
    at_first_image = pyqtSignal()  # 到达第一张
    at_last_image = pyqtSignal()   # 到达最后一张
    autoplay_finished = pyqtSignal()  # 自动播放完成
    
    def __init__(self):
        super().__init__()
        self._image_list = []
        self._current_index = -1
        self._cache = {}
        self._current_pixmap = None
        self._current_path = ""
        self._loader = None
        
        # 自动播放定时器
        self._autoplay_timer = QTimer(self)
        self._autoplay_timer.timeout.connect(self._on_autoplay_tick)
        self._autoplay_enabled = config.AUTOPLAY['enabled']
        self._autoplay_interval = config.AUTOPLAY['interval_ms']
    
    def load_file(self, file_path: str):
        """加载单个图片文件"""
        try:
            if not file_path or not os.path.exists(file_path):
                self.error_occurred.emit(f"文件不存在: {file_path}")
                return
            
            if not utils.is_supported_image(file_path):
                self.error_occurred.emit(f"不支持的格式: {file_path}")
                return
            
            directory = os.path.dirname(os.path.abspath(file_path))
            self._image_list = utils.get_images_in_directory(directory)
            
            if not self._image_list:
                self.error_occurred.emit("目录中没有图片")
                return
            
            try:
                self._current_index = self._image_list.index(os.path.abspath(file_path))
            except ValueError:
                self._current_index = 0
            
            self.list_changed.emit(len(self._image_list))
            self._load_current_image()
        except Exception as e:
            print(f"load_file error: {e}")
            self.error_occurred.emit(f"加载失败: {str(e)}")
    
    def load_directory(self, directory: str):
        """加载目录中的所有图片"""
        try:
            if not directory or not os.path.isdir(directory):
                self.error_occurred.emit(f"目录不存在: {directory}")
                return
            
            self._image_list = utils.get_images_in_directory(directory)
            
            if not self._image_list:
                self.error_occurred.emit("目录中没有图片")
                return
            
            self._current_index = 0
            self.list_changed.emit(len(self._image_list))
            self._load_current_image()
        except Exception as e:
            print(f"load_directory error: {e}")
            self.error_occurred.emit(f"加载失败: {str(e)}")
    
    def next_image(self):
        """下一张 - 不循环，到最后一张提示"""
        if not self._image_list:
            return
        
        # 检查是否已经是最后一张
        if self._current_index >= len(self._image_list) - 1:
            self.at_last_image.emit()
            return
        
        self._current_index += 1
        self._load_current_image()
    
    def previous_image(self):
        """上一张 - 不循环，到第一张提示"""
        if not self._image_list:
            return
        
        # 检查是否已经是第一张
        if self._current_index <= 0:
            self.at_first_image.emit()
            return
        
        self._current_index -= 1
        self._load_current_image()
    
    def _load_current_image(self):
        """加载当前图片"""
        if not self._image_list or self._current_index < 0:
            return
        
        file_path = self._image_list[self._current_index]
        self._current_path = file_path
        
        # 检查缓存
        if file_path in self._cache:
            self._current_pixmap = self._cache[file_path]
            self.current_changed.emit(file_path, self._current_pixmap)
            return
        
        # 取消之前的加载
        if self._loader and self._loader.isRunning():
            self._loader.wait(100)
        
        # 启动新加载线程
        self._loader = ImageLoader(file_path)
        self._loader.loaded.connect(self._on_image_loaded)
        self._loader.failed.connect(self._on_image_failed)
        self._loader.start()
    
    def _on_image_loaded(self, file_path: str, pixmap: QPixmap):
        """图片加载完成"""
        # 添加到缓存
        self._cache[file_path] = pixmap

        # 限制缓存大小，保留当前图片
        while len(self._cache) > config.MAX_CACHE_SIZE:
            # 找到最旧的非当前图片
            oldest_key = None
            for key in self._cache:
                if key != file_path:
                    oldest_key = key
                    break

            if oldest_key:
                del self._cache[oldest_key]
            else:
                # 缓存中只有当前图片，无法再清理
                break

        if file_path == self._current_path:
            self._current_pixmap = pixmap
            self.current_changed.emit(file_path, pixmap)
    
    def _on_image_failed(self, file_path: str):
        """图片加载失败"""
        self.error_occurred.emit(f"无法加载: {os.path.basename(file_path)}")
    
    # ========== 自动播放功能 ==========
    
    def start_autoplay(self, interval_ms: int = None):
        """开始自动播放"""
        if not self._image_list or len(self._image_list) <= 1:
            self.error_occurred.emit("图片数量不足，无法自动播放")
            return
        
        if interval_ms is not None:
            self._autoplay_interval = utils.clamp(
                interval_ms, 
                config.AUTOPLAY['min_interval_ms'], 
                config.AUTOPLAY['max_interval_ms']
            )
        
        self._autoplay_enabled = True
        self._autoplay_timer.start(self._autoplay_interval)
    
    def stop_autoplay(self):
        """停止自动播放"""
        self._autoplay_enabled = False
        self._autoplay_timer.stop()
    
    def is_autoplaying(self) -> bool:
        """是否正在自动播放"""
        return self._autoplay_timer.isActive()
    
    def set_autoplay_interval(self, interval_ms: int):
        """设置自动播放间隔"""
        self._autoplay_interval = utils.clamp(
            interval_ms,
            config.AUTOPLAY['min_interval_ms'],
            config.AUTOPLAY['max_interval_ms']
        )
        # 如果正在播放，更新定时器
        if self._autoplay_timer.isActive():
            self._autoplay_timer.stop()
            self._autoplay_timer.start(self._autoplay_interval)
    
    def get_autoplay_interval(self) -> int:
        """获取当前自动播放间隔"""
        return self._autoplay_interval
    
    def _on_autoplay_tick(self):
        """自动播放定时器触发"""
        if not self._image_list:
            self.stop_autoplay()
            return
        
        # 检查是否到达最后一张
        if self._current_index >= len(self._image_list) - 1:
            self.stop_autoplay()
            self.autoplay_finished.emit()
            return
        
        self._current_index += 1
        self._load_current_image()
    
    def get_image_info(self):
        """获取图片信息"""
        try:
            info = {
                'path': self._current_path,
                'filename': os.path.basename(self._current_path) if self._current_path else '',
                'index': self._current_index + 1,
                'total': len(self._image_list),
                'size': None,
                'dimensions': None,
            }
            
            if self._current_pixmap and not self._current_pixmap.isNull():
                info['dimensions'] = (self._current_pixmap.width(), self._current_pixmap.height())
            
            if self._current_path and os.path.exists(self._current_path):
                info['size'] = os.path.getsize(self._current_path)
            
            return info
        except Exception as e:
            print(f"get_image_info error: {e}")
            return {'path': '', 'filename': '', 'index': 0, 'total': 0, 'size': None, 'dimensions': None}
