"""
图片查看器 - 主程序入口
"""

import sys
import os
import traceback

# 处理打包后的路径
if getattr(sys, 'frozen', False):
    application_path = sys._MEIPASS
else:
    application_path = os.path.dirname(os.path.abspath(__file__))

if application_path not in sys.path:
    sys.path.insert(0, application_path)

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt

# 导入viewer
from viewer import MainWindow


def main():
    """主函数"""
    # 高DPI支持
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName("图片查看器")
    
    try:
        # 创建主窗口
        window = MainWindow()
        
        # 处理命令行参数
        if len(sys.argv) > 1:
            path = sys.argv[1]
            if os.path.exists(path):
                if os.path.isfile(path):
                    window.load_image(path)
                elif os.path.isdir(path):
                    window.load_directory(path)
        
        # 显示窗口
        window.show()
        
        # 运行
        sys.exit(app.exec_())
    except Exception as e:
        error_msg = traceback.format_exc()
        print(f"Error: {error_msg}")
        QMessageBox.critical(None, "错误", f"程序出错:\n{str(e)}\n\n{error_msg}")
        raise


if __name__ == "__main__":
    main()
