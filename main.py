#!/usr/bin/env python3
"""
MacOS WizTree - 磁盘空间分析工具
一个简化版的 WizTree，用于 macOS 系统上分析磁盘空间使用情况
"""

import os
import sys
import platform
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.core.scanner import FileScanner
from src.ui.main_window import MainWindow


def main():
    """主函数"""
    # 显示平台信息
    system_name = platform.system()
    print(f"平台检测: {system_name}")

    if system_name == "Darwin":
        print("macOS 平台 - 完整功能支持")
    elif system_name == "Windows":
        print("Windows 平台 - 完整功能支持")
    elif system_name == "Linux":
        print("Linux 平台 - 基本功能支持")
    else:
        print("未知平台 - 可能存在兼容性问题")

    # 创建应用实例
    app = MainWindow()

    try:
        app.run()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"程序运行出错: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())