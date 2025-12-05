#!/usr/bin/env python3
"""
功能测试脚本
测试核心功能是否正常工作
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_scanner():
    """测试扫描器功能"""
    print("🔍 测试文件扫描器...")

    try:
        from src.core.scanner import FileScanner, format_size

        scanner = FileScanner()

        # 创建一些测试文件
        test_dir = project_root / "test_data"
        test_dir.mkdir(exist_ok=True)

        # 创建测试文件
        (test_dir / "test.txt").write_text("Hello World" * 1000)  # 约 11KB
        (test_dir / "test.py").write_text("print('Hello')" * 500)  # 约 5KB
        (test_dir / "large_file.dat").write_bytes(b"x" * 50000)  # 50KB

        print(f"📁 扫描测试目录: {test_dir}")
        result = scanner.scan_directory(str(test_dir))

        print(f"✅ 扫描完成!")
        print(f"   - 总大小: {format_size(result.total_size)}")
        print(f"   - 文件数量: {result.total_files}")
        print(f"   - 文件夹数量: {result.total_folders}")
        print(f"   - 扫描时间: {result.scan_time:.2f} 秒")

        # 显示文件类型统计
        print("\n📊 文件类型统计:")
        for ext, (size, count) in result.get_extension_stats_sorted():
            print(f"   - {ext}: {format_size(size)} ({count} 个文件)")

        # 清理测试文件
        import shutil
        shutil.rmtree(test_dir)
        print("\n🧹 测试文件已清理")

        return True

    except Exception as e:
        print(f"❌ 扫描器测试失败: {e}")
        return False


def test_optimized_scanner():
    """测试优化扫描器"""
    print("\n⚡ 测试优化扫描器...")

    try:
        from src.core.optimized_scanner import OptimizedFileScanner
        from src.core.scanner import format_size

        scanner = OptimizedFileScanner()

        # 测试扫描项目根目录
        test_path = str(project_root)
        print(f"📁 扫描项目目录: {test_path}")

        result = scanner.scan_directory(test_path, max_depth=3, fast_mode=True)

        print(f"✅ 优化扫描完成!")
        print(f"   - 总大小: {format_size(result.total_size)}")
        print(f"   - 文件数量: {result.total_files}")
        print(f"   - 文件夹数量: {result.total_folders}")
        print(f"   - 扫描时间: {result.scan_time:.2f} 秒")

        return True

    except Exception as e:
        print(f"❌ 优化扫描器测试失败: {e}")
        return False


def test_ui_components():
    """测试UI组件"""
    print("\n🖼️ 测试UI组件...")

    try:
        from src.ui.charts import PieChartFrame, TreeMapFrame
        from src.core.scanner import ScanResult, format_size

        # 创建模拟数据
        result = ScanResult()
        result.total_size = 1024 * 1024  # 1MB
        result.total_files = 100
        result.total_folders = 10

        result.extension_stats = {
            ".txt": (500 * 1024, 50),   # 500KB, 50个文件
            ".py": (300 * 1024, 30),    # 300KB, 30个文件
            ".jpg": (224 * 1024, 20),   # 224KB, 20个文件
        }

        print("✅ UI组件导入成功")
        print("✅ 模拟数据创建成功")

        return True

    except Exception as e:
        print(f"❌ UI组件测试失败: {e}")
        return False


def test_imports():
    """测试所有模块导入"""
    print("\n📦 测试模块导入...")

    modules_to_test = [
        "src.core.scanner",
        "src.core.optimized_scanner",
        "src.ui.main_window",
        "src.ui.charts",
    ]

    success_count = 0
    for module_name in modules_to_test:
        try:
            __import__(module_name, fromlist=[''])
            print(f"✅ {module_name}")
            success_count += 1
        except ImportError as e:
            print(f"❌ {module_name}: {e}")

    print(f"\n📈 导入成功率: {success_count}/{len(modules_to_test)}")
    return success_count == len(modules_to_test)


def main():
    """主测试函数"""
    print("🚀 MacOS WizTree 功能测试")
    print("=" * 50)

    tests = [
        ("模块导入测试", test_imports),
        ("基础扫描器测试", test_scanner),
        ("优化扫描器测试", test_optimized_scanner),
        ("UI组件测试", test_ui_components),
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

    if passed == total:
        print("🎉 所有测试通过！应用程序已准备就绪！")
        print("\n🚀 启动命令:")
        print("   python run.py")
        print("   或者双击 start.command (macOS)")
    else:
        print("⚠️ 部分测试失败，请检查错误信息")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)