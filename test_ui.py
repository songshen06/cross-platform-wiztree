#!/usr/bin/env python3
"""
简单的UI测试脚本
"""

import sys
import tkinter as tk
from tkinter import messagebox

# 添加项目根目录到 Python 路径
project_root = __import__('pathlib').Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_basic_ui():
    """测试基础UI功能"""
    try:
        from src.ui.main_window import MainWindow

        print("正在启动UI测试...")
        root = tk.Tk()
        root.title("UI测试")
        root.geometry("400x300")

        label = tk.Label(root, text="UI组件测试", font=("Arial", 16))
        label.pack(pady=50)

        button = tk.Button(root, text="测试组件", command=test_components)
        button.pack(pady=20)

        def on_closing():
            root.quit()
            root.destroy()

        root.protocol("WM_DELETE_WINDOW", on_closing)
        root.mainloop()

        print("UI测试完成")
        return True

    except Exception as e:
        print(f"UI测试失败: {e}")
        return False


def test_components():
    """测试各个组件"""
    try:
        # 测试扫描器
        from src.core.scanner import FileScanner
        print("✓ FileScanner 导入成功")

        # 测试图表组件
        from src.ui.charts import PieChartFrame, TreeMapFrame
        print("✓ Chart components 导入成功")

        messagebox.showinfo("测试结果", "所有组件测试通过！")

    except ImportError as e:
        messagebox.showerror("导入错误", f"组件导入失败: {e}")
    except Exception as e:
        messagebox.showerror("测试错误", f"组件测试失败: {e}")


def test_full_app():
    """测试完整应用"""
    try:
        from src.ui.main_window import MainWindow

        print("正在启动完整应用程序...")
        app = MainWindow()
        app.run()
        return True

    except Exception as e:
        print(f"完整应用测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("MacOS WizTree - 测试程序")
    print("=" * 30)

    print("1. 测试基础UI")
    test_basic_ui()

    print("\n2. 测试完整应用")
    test_full_app()


if __name__ == "__main__":
    main()