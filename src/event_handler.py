"""
事件处理模块
"""

import os
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtWidgets import QFileDialog

import config


class EventHandler:
    """事件处理器"""
    
    def __init__(self, viewer):
        self._viewer = viewer
        self._is_dragging = False
        self._drag_start_pos = QPoint()
        self._drag_start_offset = QPoint()
    
    def handle_mouse_press(self, event, widget_width):
        """鼠标按下
        
        Args:
            event: 鼠标事件
            widget_width: 控件宽度，用于判断左右区域
        """
        button = event.button()
        pos = event.pos()
        
        if button == Qt.LeftButton:
            self._is_dragging = True
            self._drag_start_pos = pos
            self._drag_start_offset = self._viewer.get_offset()
            self._viewer.set_cursor(Qt.ClosedHandCursor)
            return True
        elif button == Qt.RightButton:
            # 根据点击位置判断左右区域
            # 左半边: 上一张, 右半边: 下一张
            if pos.x() < widget_width // 2:
                self._viewer.previous_image()
            else:
                self._viewer.next_image()
            return True
        elif button == Qt.MiddleButton:
            # 中键点击：重置视图
            self._viewer.reset_view()
            return True

        return False
    
    def handle_mouse_release(self, event):
        """鼠标释放"""
        if event.button() == Qt.LeftButton and self._is_dragging:
            self._is_dragging = False
            self._viewer.set_cursor(Qt.ArrowCursor)
            return True
        return False
    
    def handle_mouse_move(self, event):
        """鼠标移动"""
        if self._is_dragging:
            delta = event.pos() - self._drag_start_pos
            new_offset = self._drag_start_offset + delta
            self._viewer.set_offset(new_offset)
            return True
        return False
    
    def handle_wheel(self, event):
        """滚轮事件"""
        delta = event.angleDelta().y()
        if delta == 0:
            return False
        
        zoom_in = delta > 0
        current_scale = self._viewer.get_scale()
        
        if zoom_in:
            new_scale = current_scale * config.ZOOM_FACTOR
        else:
            new_scale = current_scale / config.ZOOM_FACTOR
        
        new_scale = max(config.MIN_SCALE, min(config.MAX_SCALE, new_scale))
        self._viewer.zoom_from_center(new_scale)
        return True
    
    def handle_key_press(self, event):
        """键盘按下"""
        key = event.key()
        modifiers = event.modifiers()
        
        if key in (Qt.Key_Right, Qt.Key_Down, Qt.Key_Space):
            self._viewer.next_image()
            return True
        elif key in (Qt.Key_Left, Qt.Key_Up):
            self._viewer.previous_image()
            return True
        elif key == Qt.Key_O and modifiers == Qt.ControlModifier:
            self._open_file()
            return True
        elif key == Qt.Key_F and modifiers == Qt.ControlModifier:
            self._open_folder()
            return True
        elif key == Qt.Key_R:
            self._viewer.reset_view()
            return True
        elif key == Qt.Key_Escape:
            self._viewer.close()
            return True
        elif key in (Qt.Key_Plus, Qt.Key_Equal):
            self._viewer.zoom_from_center(min(self._viewer.get_scale() * config.ZOOM_FACTOR, config.MAX_SCALE))
            return True
        elif key == Qt.Key_Minus:
            self._viewer.zoom_from_center(max(self._viewer.get_scale() / config.ZOOM_FACTOR, config.MIN_SCALE))
            return True
        
        return False
    
    def handle_key_release(self, event):
        """键盘释放"""
        return False
    
    def _open_file(self):
        """打开文件"""
        formats = " ".join(f"*{fmt}" for fmt in config.SUPPORTED_FORMATS)
        filters = f"图片文件 ({formats});;所有文件 (*.*)"

        file_path, _ = QFileDialog.getOpenFileName(
            self._viewer, "选择图片", config.get_last_folder(), filters
        )

        if file_path:
            folder = os.path.dirname(os.path.abspath(file_path))
            config.set_last_folder(folder)
            self._viewer.load_image(file_path)
    
    def _open_folder(self):
        """打开文件夹 - 使用上次位置"""
        folder_path = QFileDialog.getExistingDirectory(
            self._viewer, "选择图片文件夹", config.get_last_folder()
        )

        if folder_path:
            config.set_last_folder(folder_path)
            self._viewer.load_directory(folder_path)
