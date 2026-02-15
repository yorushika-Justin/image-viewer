"""
图片查看器核心模块 - 纯黑主题 + 自动播放
"""

import os

from PyQt5.QtCore import Qt, QPoint, QSize, QRect, QTimer
from PyQt5.QtGui import QPainter, QColor, QFont, QCursor
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QDesktopWidget, QPushButton, QFrame,
    QSizePolicy, QDialog, QSlider, QMessageBox
)

import config
import utils
from image_manager import ImageManager
from event_handler import EventHandler


class AutoplayDialog(QDialog):
    """自动播放设置对话框"""
    
    def __init__(self, parent=None, current_interval=3000):
        super().__init__(parent)
        self.setWindowTitle("自动播放设置")
        self.setFixedSize(320, 180)
        self._setup_ui(current_interval)
        self._setup_style()
    
    def _setup_ui(self, current_interval):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 间隔时间设置
        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("播放间隔:"))
        
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(500, 10000)  # 0.5秒到10秒
        self.slider.setValue(current_interval)
        self.slider.setTickPosition(QSlider.TicksBelow)
        self.slider.setTickInterval(1000)
        self.slider.valueChanged.connect(self._on_slider_changed)
        interval_layout.addWidget(self.slider)
        
        self.lbl_value = QLabel(f"{current_interval / 1000:.1f}秒")
        self.lbl_value.setFixedWidth(50)
        interval_layout.addWidget(self.lbl_value)
        
        layout.addLayout(interval_layout)
        
        # 说明文字
        hint = QLabel("提示: 自动播放到最后一张后会自动停止")
        hint.setStyleSheet(f"color: {config.COLORS['text_dim']}; font-size: 11px;")
        layout.addWidget(hint)
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_ok = QPushButton("确定")
        self.btn_ok.setFixedSize(70, 28)
        self.btn_ok.clicked.connect(self.accept)
        btn_layout.addWidget(self.btn_ok)
        
        self.btn_cancel = QPushButton("取消")
        self.btn_cancel.setFixedSize(70, 28)
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)
        
        layout.addLayout(btn_layout)
    
    def _setup_style(self):
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {config.COLORS['bg_dark']};
            }}
            QLabel {{
                color: {config.COLORS['text']};
                font-family: "Microsoft YaHei";
                font-size: 13px;
            }}
            QPushButton {{
                background-color: {config.COLORS['bg_light']};
                color: {config.COLORS['text']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 3px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {config.COLORS['accent']};
                border-color: {config.COLORS['accent']};
            }}
            QSlider::groove:horizontal {{
                height: 6px;
                background: {config.COLORS['bg_light']};
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                width: 16px;
                height: 16px;
                background: {config.COLORS['accent']};
                border-radius: 8px;
                margin: -5px 0;
            }}
            QSlider::sub-page:horizontal {{
                background: {config.COLORS['accent']};
                border-radius: 3px;
            }}
        """)
    
    def _on_slider_changed(self, value):
        self.lbl_value.setText(f"{value / 1000:.1f}秒")
    
    def get_interval(self):
        return self.slider.value()


class ImageWidget(QWidget):
    """图片显示组件 - 纯黑背景"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._pixmap = None
        self._original_size = QSize()
        self._scale = 1.0
        self._offset = QPoint(0, 0)
        self.setMouseTracking(True)
        self.setMinimumSize(400, 300)
        # 纯黑背景
        self.setStyleSheet(f"background-color: {config.COLORS['bg_dark']};")
    
    def set_pixmap(self, pixmap):
        """设置图片"""
        self._pixmap = pixmap
        if pixmap and not pixmap.isNull():
            self._original_size = pixmap.size()
            self.fit_to_window()
        else:
            self._original_size = QSize()
            self._scale = 1.0
            self._offset = QPoint(0, 0)
        self.update()
    
    def fit_to_window(self):
        """适应窗口"""
        if not self._pixmap or self._pixmap.isNull() or self._original_size.isEmpty():
            return
        
        available = self.size() - QSize(40, 40)
        w_ratio = available.width() / self._original_size.width()
        h_ratio = available.height() / self._original_size.height()
        self._scale = max(min(w_ratio, h_ratio), config.MIN_SCALE)
        self._offset = QPoint(0, 0)
        self.update()
    
    def get_scale(self):
        return self._scale
    
    def set_scale(self, scale):
        self._scale = utils.clamp(scale, config.MIN_SCALE, config.MAX_SCALE)
        self.update()
    
    def get_offset(self):
        return self._offset
    
    def set_offset(self, offset):
        self._offset = offset
        self.update()
    
    def zoom_from_center(self, new_scale):
        """从中心缩放"""
        if not self._pixmap or self._pixmap.isNull():
            return
        
        new_scale = utils.clamp(new_scale, config.MIN_SCALE, config.MAX_SCALE)
        center = QPoint(self.width() // 2, self.height() // 2)
        old_scale = self._scale
        
        old_w = int(self._original_size.width() * old_scale)
        old_h = int(self._original_size.height() * old_scale)
        old_x = (self.width() - old_w) // 2 + self._offset.x()
        old_y = (self.height() - old_h) // 2 + self._offset.y()
        
        rel_x = (center.x() - old_x) / old_scale if old_scale > 0 else 0
        rel_y = (center.y() - old_y) / old_scale if old_scale > 0 else 0
        
        self._scale = new_scale
        new_w = int(self._original_size.width() * self._scale)
        new_h = int(self._original_size.height() * self._scale)
        new_x = center.x() - int(rel_x * self._scale)
        new_y = center.y() - int(rel_y * self._scale)
        expected_x = (self.width() - new_w) // 2
        expected_y = (self.height() - new_h) // 2
        
        self._offset = QPoint(new_x - expected_x, new_y - expected_y)
        self.update()
    
    def reset_view(self):
        self.fit_to_window()
    
    def paintEvent(self, event):
        """绘制 - 纯黑背景"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 纯黑背景，不绘制棋盘格
        painter.fillRect(self.rect(), QColor(config.COLORS['bg_dark']))
        
        if not self._pixmap or self._pixmap.isNull():
            self._draw_empty_hint(painter)
            return
        
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        
        draw_w = int(self._original_size.width() * self._scale)
        draw_h = int(self._original_size.height() * self._scale)
        x = (self.width() - draw_w) // 2 + self._offset.x()
        y = (self.height() - draw_h) // 2 + self._offset.y()
        
        # 图片阴影
        shadow_rect = QRect(x + 4, y + 4, draw_w, draw_h)
        painter.fillRect(shadow_rect, QColor(0, 0, 0, 80))
        
        # 图片
        painter.drawPixmap(QRect(x, y, draw_w, draw_h), self._pixmap)
    
    def _draw_empty_hint(self, painter):
        """绘制空状态提示"""
        center_x = self.width() // 2
        center_y = self.height() // 2 - 30
        
        # 图标背景圆
        painter.setBrush(QColor(config.COLORS['bg_light']))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(center_x - 40, center_y - 40, 80, 80)
        
        # 图片图标
        painter.setPen(QColor(config.COLORS['accent']))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(center_x - 20, center_y - 16, 40, 30, 3, 3)
        painter.drawLine(center_x - 12, center_y + 2, center_x - 4, center_y - 6)
        painter.drawLine(center_x - 4, center_y - 6, center_x + 4, center_y + 2)
        painter.drawLine(center_x + 4, center_y + 2, center_x + 12, center_y - 6)
        
        # 文字
        painter.setPen(QColor(config.COLORS['text_dim']))
        font = QFont("Microsoft YaHei", 12)
        painter.setFont(font)
        text_rect = QRect(0, center_y + 55, self.width(), 30)
        painter.drawText(text_rect, Qt.AlignCenter, "拖拽图片到此处 或 按 Ctrl+O 打开")
        
        font.setPointSize(10)
        painter.setFont(font)
        hint_rect = QRect(0, center_y + 85, self.width(), 25)
        painter.drawText(hint_rect, Qt.AlignCenter, "滚轮缩放 | 左键拖动 | 左半区右键上一张 | 右半区右键下一张")


class ToolbarButton(QPushButton):
    """工具栏按钮"""
    
    def __init__(self, text, tooltip, parent=None, checkable=False):
        super().__init__(text, parent)
        self.setToolTip(tooltip)
        self.setFixedSize(config.SIZES['button_width'], config.SIZES['button_height'])
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setCheckable(checkable)
        self._setup_style()
    
    def _setup_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLORS['bg_light']};
                color: {config.COLORS['text']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 3px;
                font-size: 12px;
                font-family: "Microsoft YaHei";
            }}
            QPushButton:hover {{
                background-color: {config.COLORS['accent']};
                border-color: {config.COLORS['accent']};
            }}
            QPushButton:pressed {{
                background-color: {config.COLORS['accent_hover']};
            }}
            QPushButton:checked {{
                background-color: {config.COLORS['accent']};
                border-color: {config.COLORS['accent']};
            }}
        """)


class ToastLabel(QLabel):
    """中间提示标签 - 小而精致"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedHeight(32)
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {config.COLORS['bg_light']};
                color: {config.COLORS['accent']};
                border: 1px solid {config.COLORS['accent']};
                border-radius: 16px;
                font-size: 13px;
                font-family: "Microsoft YaHei";
                padding: 0 20px;
            }}
        """)
        self.hide()
    
    def show_message(self, message, duration=1500):
        """显示提示消息"""
        self.setText(message)
        self.adjustSize()
        # 居中显示
        parent = self.parent()
        if parent:
            x = (parent.width() - self.width()) // 2
            y = (parent.height() - self.height()) // 2
            self.move(x, y)
        self.show()
        self.raise_()
        QTimer.singleShot(duration, self.hide)


class MainWindow(QMainWindow):
    """主窗口 - 纯黑主题 + 自动播放"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle(config.WINDOW_TITLE)
        self.setMinimumSize(config.MIN_WIDTH, config.MIN_HEIGHT)
        
        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 顶部工具栏
        self._toolbar = self._create_toolbar()
        layout.addWidget(self._toolbar)
        
        # 图片显示区域容器
        self._image_container = QWidget()
        container_layout = QVBoxLayout(self._image_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        
        # 图片显示区域
        self._image_widget = ImageWidget()
        container_layout.addWidget(self._image_widget)
        
        # 中间提示标签
        self._toast = ToastLabel(self._image_container)
        
        layout.addWidget(self._image_container)
        
        # 底部状态栏
        self._statusbar = self._create_statusbar()
        layout.addWidget(self._statusbar)
        
        # 图片管理器
        self._image_manager = ImageManager()
        self._image_manager.current_changed.connect(self._on_image_changed)
        self._image_manager.error_occurred.connect(self._on_error)
        self._image_manager.at_first_image.connect(self._on_at_first)
        self._image_manager.at_last_image.connect(self._on_at_last)
        self._image_manager.autoplay_finished.connect(self._on_autoplay_finished)
        
        # 事件处理器
        self._event_handler = EventHandler(self)
        
        # 窗口居中
        self._center_window()
        
        # 设置窗口样式 - 纯黑
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {config.COLORS['bg_dark']};
            }}
        """)
        
        self.setAcceptDrops(True)
    
    def resizeEvent(self, event):
        """窗口大小改变时重新居中提示标签"""
        super().resizeEvent(event)
        if self._toast.isVisible():
            x = (self._image_container.width() - self._toast.width()) // 2
            y = (self._image_container.height() - self._toast.height()) // 2
            self._toast.move(x, y)
    
    def _create_toolbar(self):
        """创建顶部工具栏"""
        toolbar = QFrame()
        toolbar.setFixedHeight(config.SIZES['toolbar_height'])
        toolbar.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLORS['bg_medium']};
                border-bottom: 1px solid {config.COLORS['border']};
            }}
        """)
        
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)
        
        # 文件操作组
        self.btn_open = ToolbarButton("打开文件", "Ctrl+O")
        self.btn_open.clicked.connect(self._open_file)
        layout.addWidget(self.btn_open)
        
        self.btn_folder = ToolbarButton("打开文件夹", "Ctrl+F")
        self.btn_folder.clicked.connect(self._open_folder)
        layout.addWidget(self.btn_folder)
        
        layout.addSpacing(15)
        
        # 导航组
        self.btn_prev = ToolbarButton("上一张", "←")
        self.btn_prev.clicked.connect(self.previous_image)
        layout.addWidget(self.btn_prev)
        
        self.btn_next = ToolbarButton("下一张", "→/空格")
        self.btn_next.clicked.connect(self.next_image)
        layout.addWidget(self.btn_next)
        
        layout.addSpacing(15)
        
        # 缩放控制组
        self.btn_zoom_out = ToolbarButton("缩小", "-")
        self.btn_zoom_out.clicked.connect(self._zoom_out)
        layout.addWidget(self.btn_zoom_out)
        
        self.btn_reset = ToolbarButton("适应窗口", "R")
        self.btn_reset.clicked.connect(self.reset_view)
        layout.addWidget(self.btn_reset)
        
        self.btn_zoom_in = ToolbarButton("放大", "+")
        self.btn_zoom_in.clicked.connect(self._zoom_in)
        layout.addWidget(self.btn_zoom_in)
        
        layout.addSpacing(15)
        
        # 自动播放组
        self.btn_autoplay = ToolbarButton("▶ 播放", "自动播放 (P)", checkable=True)
        self.btn_autoplay.clicked.connect(self._toggle_autoplay)
        layout.addWidget(self.btn_autoplay)
        
        self.btn_autoplay_settings = ToolbarButton("设置", "播放设置")
        self.btn_autoplay_settings.clicked.connect(self._show_autoplay_settings)
        layout.addWidget(self.btn_autoplay_settings)
        
        layout.addStretch()
        
        return toolbar
    
    def _create_statusbar(self):
        """创建底部状态栏"""
        statusbar = QFrame()
        statusbar.setFixedHeight(config.SIZES['statusbar_height'])
        statusbar.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLORS['bg_medium']};
                border-top: 1px solid {config.COLORS['border']};
            }}
        """)
        
        layout = QHBoxLayout(statusbar)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(20)
        
        # 文件名
        self.lbl_filename = QLabel("就绪")
        self.lbl_filename.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(self.lbl_filename)
        
        # 尺寸
        self.lbl_dimensions = QLabel("")
        self.lbl_dimensions.setStyleSheet(f"color: {config.COLORS['text_dim']};")
        layout.addWidget(self.lbl_dimensions)
        
        # 文件大小
        self.lbl_filesize = QLabel("")
        self.lbl_filesize.setStyleSheet(f"color: {config.COLORS['text_dim']};")
        layout.addWidget(self.lbl_filesize)
        
        # 缩放比例
        self.lbl_scale = QLabel("100%")
        self.lbl_scale.setFixedWidth(50)
        self.lbl_scale.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.lbl_scale.setStyleSheet(f"color: {config.COLORS['text_dim']};")
        layout.addWidget(self.lbl_scale)
        
        # 计数
        self.lbl_count = QLabel("0/0")
        self.lbl_count.setFixedWidth(60)
        self.lbl_count.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.lbl_count.setStyleSheet(f"color: {config.COLORS['text_dim']};")
        layout.addWidget(self.lbl_count)
        
        return statusbar
    
    # ========== 自动播放功能 ==========
    
    def _toggle_autoplay(self):
        """切换自动播放状态"""
        if self._image_manager.is_autoplaying():
            self._stop_autoplay()
        else:
            self._start_autoplay()
    
    def _start_autoplay(self):
        """开始自动播放"""
        info = self._image_manager.get_image_info()
        if info['total'] <= 1:
            QMessageBox.information(self, "提示", "图片数量不足，无法自动播放")
            self.btn_autoplay.setChecked(False)
            return
        
        self._image_manager.start_autoplay()
        self.btn_autoplay.setText("⏸ 暂停")
        self.btn_autoplay.setToolTip("暂停播放 (P)")
        self._update_statusbar()
    
    def _stop_autoplay(self):
        """停止自动播放"""
        self._image_manager.stop_autoplay()
        self.btn_autoplay.setChecked(False)
        self.btn_autoplay.setText("▶ 播放")
        self.btn_autoplay.setToolTip("自动播放 (P)")
        self._update_statusbar()
    
    def _show_autoplay_settings(self):
        """显示自动播放设置对话框"""
        dialog = AutoplayDialog(self, self._image_manager.get_autoplay_interval())
        if dialog.exec_() == QDialog.Accepted:
            interval = dialog.get_interval()
            self._image_manager.set_autoplay_interval(interval)
            self._update_statusbar()
    
    def _on_autoplay_finished(self):
        """自动播放完成"""
        self._stop_autoplay()
        self._toast.show_message("自动播放完成", 2000)
    
    # ========== 边界提示 ==========
    
    def _on_at_first(self):
        """到达第一张图片"""
        self._toast.show_message("已经是第一张了", 1500)
    
    def _on_at_last(self):
        """到达最后一张图片"""
        self._toast.show_message("已经是最后一张了", 1500)
    
    # ========== 其他方法 ==========
    
    def _zoom_in(self):
        """放大"""
        new_scale = min(self._image_widget.get_scale() * config.ZOOM_FACTOR, config.MAX_SCALE)
        self.zoom_from_center(new_scale)
    
    def _zoom_out(self):
        """缩小"""
        new_scale = max(self._image_widget.get_scale() / config.ZOOM_FACTOR, config.MIN_SCALE)
        self.zoom_from_center(new_scale)
    
    def _center_window(self):
        """窗口居中"""
        screen = QDesktopWidget().screenGeometry()
        x = (screen.width() - config.DEFAULT_WIDTH) // 2
        y = (screen.height() - config.DEFAULT_HEIGHT) // 2
        self.setGeometry(x, y, config.DEFAULT_WIDTH, config.DEFAULT_HEIGHT)
    
    def _on_image_changed(self, file_path, pixmap):
        """图片改变"""
        self._image_widget.set_pixmap(pixmap)
        self._update_statusbar()
        self.setWindowTitle(f"{os.path.basename(file_path)} - {config.WINDOW_TITLE}")
    
    def _on_error(self, message):
        """错误处理"""
        self.lbl_filename.setText(f"错误: {message}")
        self.lbl_filename.setStyleSheet(f"color: {config.COLORS['warning']};")
    
    def _update_statusbar(self):
        """更新状态栏"""
        info = self._image_manager.get_image_info()
        
        if info['filename']:
            prefix = ""
            if self._image_manager.is_autoplaying():
                interval = self._image_manager.get_autoplay_interval()
                prefix = f"[自动播放 {interval/1000:.1f}秒] "
            self.lbl_filename.setText(prefix + info['filename'])
            self.lbl_filename.setStyleSheet(f"color: {config.COLORS['text']};")
        else:
            self.lbl_filename.setText("就绪")
            self.lbl_filename.setStyleSheet(f"color: {config.COLORS['text_dim']};")
        
        if info['dimensions']:
            w, h = info['dimensions']
            self.lbl_dimensions.setText(f"{w} x {h}")
        else:
            self.lbl_dimensions.setText("")
        
        if info['size']:
            self.lbl_filesize.setText(utils.format_file_size(info['size']))
        else:
            self.lbl_filesize.setText("")
        
        self.lbl_scale.setText(f"{int(self._image_widget.get_scale() * 100)}%")
        self.lbl_count.setText(f"{info['index']}/{info['total']}")
    
    def _open_file(self):
        self._event_handler._open_file()
    
    def _open_folder(self):
        """打开文件夹 - 使用上次位置"""
        from PyQt5.QtWidgets import QFileDialog
        
        # 获取上次打开的文件夹
        last_folder = config.get_last_folder()
        
        folder_path = QFileDialog.getExistingDirectory(
            self, "选择图片文件夹", last_folder
        )
        
        if folder_path:
            # 保存这次打开的文件夹
            config.set_last_folder(folder_path)
            self.load_directory(folder_path)
    
    # 公共接口
    def load_image(self, file_path):
        self._image_manager.load_file(file_path)
    
    def load_directory(self, directory):
        self._image_manager.load_directory(directory)
    
    def next_image(self):
        self._image_manager.next_image()
    
    def previous_image(self):
        self._image_manager.previous_image()
    
    def reset_view(self):
        self._image_widget.reset_view()
        self._update_statusbar()
    
    def get_scale(self):
        return self._image_widget.get_scale()
    
    def get_offset(self):
        return self._image_widget.get_offset()
    
    def set_offset(self, offset):
        self._image_widget.set_offset(offset)
    
    def set_cursor(self, cursor):
        self._image_widget.setCursor(QCursor(cursor))
    
    def zoom_from_center(self, scale):
        self._image_widget.zoom_from_center(scale)
        self._update_statusbar()
    
    # 事件处理
    def mousePressEvent(self, event):
        if self._event_handler.handle_mouse_press(event, self._image_widget.width()):
            return
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        if self._event_handler.handle_mouse_release(event):
            return
        super().mouseReleaseEvent(event)
    
    def mouseMoveEvent(self, event):
        if self._event_handler.handle_mouse_move(event):
            return
        super().mouseMoveEvent(event)
    
    def wheelEvent(self, event):
        if self._event_handler.handle_wheel(event):
            return
        super().wheelEvent(event)
    
    def keyPressEvent(self, event):
        # 自动播放快捷键 P
        if event.key() == Qt.Key_P:
            self._toggle_autoplay()
            return
        if self._event_handler.handle_key_press(event):
            return
        super().keyPressEvent(event)
    
    def keyReleaseEvent(self, event):
        if self._event_handler.handle_key_release(event):
            return
        super().keyReleaseEvent(event)
    
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path:
                if os.path.isfile(path):
                    self.load_image(path)
                elif os.path.isdir(path):
                    # 保存拖拽的文件夹路径
                    config.set_last_folder(path)
                    self.load_directory(path)
    
    def closeEvent(self, event):
        """关闭窗口时停止自动播放"""
        self._image_manager.stop_autoplay()
        event.accept()
