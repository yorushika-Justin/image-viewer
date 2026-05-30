"""
打包脚本 - 用于将Python程序打包成exe可执行文件

本脚本使用PyInstaller将图片查看器打包为独立的Windows可执行文件。
打包后的exe文件可以在没有Python环境的电脑上运行。

使用方法:
    python build.py

打包完成后，exe文件位于 dist/图片查看器.exe
"""

import os
import sys
import shutil
import subprocess


def clean_build_dirs():
    """清理构建目录
    
    删除之前构建生成的临时文件和目录，确保干净的构建环境。
    """
    dirs_to_remove = ['build', 'dist', '__pycache__']
    
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            print(f"正在清理: {dir_name}")
            shutil.rmtree(dir_name)
    
    # 清理.spec文件
    for file in os.listdir('.'):
        if file.endswith('.spec'):
            print(f"正在清理: {file}")
            os.remove(file)


def build_exe():
    """执行打包操作
    
    使用PyInstaller打包Python程序为exe文件。
    """
    
    # 确保在正确的目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # 构建PyInstaller命令
    cmd = [
        'pyinstaller',
        '--onefile',              # 打包成单个exe文件
        '--noconsole',            # 不显示控制台窗口
        '--name', '图片查看器',    # 生成的exe文件名
        '--clean',                # 清理临时文件
        '--noconfirm',            # 不确认覆盖
        # 关键：将src目录作为模块路径添加
        '--paths', 'src',
        # 指定入口文件
        os.path.join('src', 'main.py')
    ]
    
    # 添加隐藏导入（确保PyInstaller能检测到这些依赖）
    hidden_imports = [
        'PyQt5.sip',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'src.config',
        'src.utils',
        'src.image_manager',
        'src.event_handler',
        'src.viewer',
    ]
    
    for imp in hidden_imports:
        cmd.extend(['--hidden-import', imp])
    
    print("开始打包...")
    print(f"命令: {' '.join(cmd)}")
    print()
    
    # 执行打包命令
    try:
        result = subprocess.run(cmd, check=True, capture_output=False)
        print("\n打包成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n打包失败: {e}")
        return False
    except FileNotFoundError:
        print("\n错误: 未找到PyInstaller，请先安装: pip install pyinstaller")
        return False


def copy_additional_files():
    """复制额外文件到dist目录
    
    将源代码等文件复制到输出目录，方便用户查看。
    """
    # 创建源代码备份目录
    src_backup_dir = os.path.join('dist', 'source_code')
    os.makedirs(src_backup_dir, exist_ok=True)
    
    # 复制源代码文件
    src_files = [
        'main.py',
        'viewer.py',
        'image_manager.py',
        'event_handler.py',
        'config.py',
        'utils.py'
    ]
    
    src_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
    
    for file in src_files:
        src_path = os.path.join(src_dir, file)
        if os.path.exists(src_path):
            shutil.copy2(src_path, src_backup_dir)
            print(f"已复制: {file}")
    
    print(f"\n源代码已备份到: {src_backup_dir}")


def main():
    """主函数
    
    执行完整的打包流程:
    1. 检查PyInstaller
    2. 清理旧文件
    3. 执行打包
    4. 复制额外文件
    """
    print("=" * 50)
    print("图片查看器 - 打包工具")
    print("=" * 50)
    print()
    
    # 检查Python环境
    print(f"Python版本: {sys.version}")
    print(f"当前目录: {os.getcwd()}")
    print()
    
    # 检查PyInstaller
    try:
        import PyInstaller
        print(f"PyInstaller版本: {PyInstaller.__version__}")
    except ImportError:
        print("错误: 未安装PyInstaller")
        print("请运行: pip install pyinstaller")
        return 1
    
    # 检查PyQt5
    try:
        import PyQt5
        print("PyQt5: 已安装")
    except ImportError:
        print("错误: 未安装PyQt5")
        print("请运行: pip install PyQt5")
        return 1
    
    print()
    
    # 清理旧文件
    print("清理旧的构建文件...")
    clean_build_dirs()
    print()
    
    # 执行打包
    if not build_exe():
        return 1
    
    print()
    
    # 复制源代码
    print("复制源代码文件...")
    copy_additional_files()
    
    print()
    print("=" * 50)
    print("打包完成!")
    print("=" * 50)
    print()
    print(f"可执行文件位置: {os.path.abspath(os.path.join('dist', '图片查看器.exe'))}")
    print(f"源代码位置: {os.path.abspath(os.path.join('dist', 'source_code'))}")
    print()
    print("提示:")
    print("- 可以直接运行 exe 文件")
    print("- 可以将 exe 文件复制到任意位置使用")
    print("- 首次运行可能需要几秒钟启动")
    print()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
