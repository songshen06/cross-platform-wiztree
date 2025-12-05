#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows GUI 启动脚本
无控制台窗口，直接启动GUI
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
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口

        result = messagebox.askyesno(
            "缺少依赖包",
            f"缺少以下依赖包:\n" + "\n".join(f"  • {dep}" for dep in missing_deps) +
            "\n\n是否自动安装这些包？"
        )

        if result:
            import subprocess
            try:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install"
                ] + missing_deps)
                messagebox.showinfo("安装成功", "依赖包安装完成！")
                return True
            except subprocess.CalledProcessError:
                messagebox.showerror(
                    "安装失败",
                    "依赖包安装失败，请手动运行:\n" +
                    "pip install -r requirements.txt"
                )
                return False
        else:
            return False

    return True


def main():
    """主函数"""
    try:
        # 检查依赖
        if not check_dependencies():
            return 1

        # 导入并运行主应用
        from src.ui.main_window import MainWindow

        app = MainWindow()
        app.run()

    except ImportError as e:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("导入错误", f"无法导入模块: {e}")
        return 1

    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("运行错误", f"程序运行出错: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())