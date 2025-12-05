#!/usr/bin/env python3
"""
跨平台兼容性测试脚本
"""

import sys
import platform
import subprocess
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_platform_detection():
    """测试平台检测"""
    print("🔍 平台检测测试...")
    system = platform.system()
    print(f"  当前平台: {system}")

    if system == "Windows":
        print("  ✅ Windows 平台检测正确")
    elif system == "Darwin":
        print("  ✅ macOS 平台检测正确")
    elif system == "Linux":
        print("  ✅ Linux 平台检测正确")
    else:
        print(f"  ⚠️  未知平台: {system}")

    return True


def test_file_operations():
    """测试文件操作兼容性"""
    print("\n📁 文件操作测试...")

    try:
        # 测试路径操作
        test_path = project_root / "test_cross_platform_temp"
        test_path.mkdir(exist_ok=True)

        # 创建测试文件
        test_file = test_path / "test.txt"
        test_file.write_text("Hello Cross-Platform!")

        # 读取测试
        content = test_file.read_text()
        assert content == "Hello Cross-Platform!", "文件读写测试失败"

        # 清理
        test_file.unlink()
        test_path.rmdir()

        print("  ✅ 文件操作兼容性测试通过")
        return True

    except Exception as e:
        print(f"  ❌ 文件操作测试失败: {e}")
        return False


def test_gui_imports():
    """测试GUI组件导入"""
    print("\n🖼️ GUI 组件测试...")

    try:
        import tkinter
        print("  ✅ tkinter 导入成功")

        from src.ui.main_window import MainWindow
        print("  ✅ MainWindow 导入成功")

        from src.ui.charts import PieChartFrame, TreeMapFrame
        print("  ✅ 图表组件导入成功")

        return True

    except ImportError as e:
        print(f"  ❌ GUI 组件导入失败: {e}")
        return False


def test_scanner_functionality():
    """测试扫描器功能"""
    print("\n🔍 扫描器功能测试...")

    try:
        from src.core.scanner import FileScanner, format_size
        from src.core.optimized_scanner import OptimizedFileScanner

        # 测试基础扫描器
        scanner = FileScanner()
        result = scanner.scan_directory(str(project_root), max_depth=1)
        print(f"  ✅ 基础扫描器: 扫描完成，耗时 {result.scan_time:.2f}秒")

        # 测试优化扫描器
        opt_scanner = OptimizedFileScanner()
        opt_result = opt_scanner.scan_directory(str(project_root), max_depth=1, fast_mode=True)
        print(f"  ✅ 优化扫描器: 扫描完成，耗时 {opt_result.scan_time:.2f}秒")

        return True

    except Exception as e:
        print(f"  ❌ 扫描器测试失败: {e}")
        return False


def test_platform_specific_features():
    """测试平台特定功能"""
    print("\n🌟 平台特定功能测试...")

    system = platform.system()

    try:
        if system == "Windows":
            # 测试 Windows 特定功能
            import subprocess
            result = subprocess.run(["echo", "Windows"], capture_output=True, text=True)
            if result.returncode == 0:
                print("  ✅ Windows 命令执行正常")
            else:
                print("  ⚠️  Windows 命令执行异常")

        elif system == "Darwin":
            # 测试 macOS 特定功能
            import subprocess
            result = subprocess.run(["which", "open"], capture_output=True, text=True)
            if result.returncode == 0:
                print("  ✅ macOS open 命令可用")
            else:
                print("  ⚠️  macOS open 命令不可用")

        elif system == "Linux":
            # 测试 Linux 特定功能
            import subprocess
            result = subprocess.run(["which", "xdg-open"], capture_output=True, text=True)
            if result.returncode == 0:
                print("  ✅ Linux xdg-open 命令可用")
            else:
                print("  ⚠️  Linux xdg-open 命令不可用")

        return True

    except Exception as e:
        print(f"  ❌ 平台特定功能测试失败: {e}")
        return False


def test_dependencies():
    """测试依赖包"""
    print("\n📦 依赖包测试...")

    dependencies = [
        ("tkinter", "tkinter"),
        ("matplotlib", "matplotlib"),
        ("numpy", "numpy"),
        ("psutil", "psutil"),
    ]

    all_good = True
    for name, import_name in dependencies:
        try:
            __import__(import_name)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - 缺失")
            all_good = False

    return all_good


def main():
    """主测试函数"""
    print("🚀 跨平台兼容性测试")
    print("=" * 50)

    tests = [
        ("平台检测", test_platform_detection),
        ("文件操作", test_file_operations),
        ("GUI 组件", test_gui_imports),
        ("扫描器功能", test_scanner_functionality),
        ("平台特定功能", test_platform_specific_features),
        ("依赖包检查", test_dependencies),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                print(f"✅ {test_name} 通过")
                passed += 1
            else:
                print(f"❌ {test_name} 失败")
        except Exception as e:
            print(f"❌ {test_name} 出错: {e}")

    print(f"\n{'='*50}")
    print(f"🎯 测试总结: {passed}/{total} 通过")

    # 平台特定建议
    system = platform.system()
    print(f"\n🖥️  当前平台: {system}")

    if system == "Windows":
        print("💡 Windows 使用建议:")
        print("   - 运行 run_windows.bat 启动")
        print("   - 或双击 start_windows.pyw")
    elif system == "Darwin":
        print("💡 macOS 使用建议:")
        print("   - 运行 python run.py")
        print("   - 或双击 start.command")
    elif system == "Linux":
        print("💡 Linux 使用建议:")
        print("   - 确保安装了 python3-tk")
        print("   - 运行 python run.py")

    if passed == total:
        print("\n🎉 所有测试通过！应用程序在此平台上完全兼容！")
    else:
        print(f"\n⚠️  {total-passed} 个测试失败，可能需要额外配置")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)