#!/usr/bin/env python3
"""
MacOS WizTree 启动脚本
检查依赖并启动应用程序
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def check_dependencies():
    """检查必要的依赖"""
    missing_deps = []

    try:
        import tkinter
    except ImportError:
        missing_deps.append("tkinter")

    try:
        import matplotlib
    except ImportError:
        missing_deps.append("matplotlib")

    try:
        import numpy
    except ImportError:
        missing_deps.append("numpy")

    try:
        import psutil
    except ImportError:
        missing_deps.append("psutil")

    if missing_deps:
        print("缺少以下依赖包:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\n请运行以下命令安装依赖:")
        print("pip install -r requirements.txt")
        return False

    return True


def main():
    """主函数"""
    print("MacOS WizTree - 磁盘空间分析工具")
    print("=" * 40)

    # 检查依赖
    if not check_dependencies():
        input("\n按 Enter 键退出...")
        return 1

    print("依赖检查通过，启动应用程序...")

    try:
        # 导入并运行主应用
        from src.ui.main_window import MainWindow

        app = MainWindow()
        app.run()

    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保所有依赖都已正确安装")
        input("\n按 Enter 键退出...")
        return 1
    except Exception as e:
        print(f"程序运行出错: {e}")
        input("\n按 Enter 键退出...")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())