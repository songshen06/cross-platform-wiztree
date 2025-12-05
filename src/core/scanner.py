"""
文件系统扫描器
负责扫描指定路径的文件和文件夹，计算大小和统计信息
"""

import os
import threading
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Callable
from collections import defaultdict
import time


class FileInfo:
    """文件信息类"""

    def __init__(self, path: Path, size: int = 0):
        self.path = path
        self.size = size
        self.name = path.name
        self.extension = path.suffix.lower() if path.suffix.lower() else "无扩展名"
        self.is_directory = path.is_dir()

    def __repr__(self):
        return f"FileInfo({self.name}, {self.size:,} bytes)"


class ScanResult:
    """扫描结果类"""

    def __init__(self):
        self.total_size = 0
        self.total_files = 0
        self.total_folders = 0
        self.folder_stats: Dict[str, FileInfo] = {}
        self.extension_stats: Dict[str, Tuple[int, int]] = defaultdict(lambda: (0, 0))  # {ext: (size, count)}
        self.scan_time = 0
        self.scanned_path = ""

    def get_extension_stats_sorted(self) -> List[Tuple[str, Tuple[int, int]]]:
        """按大小排序的扩展名统计"""
        return sorted(self.extension_stats.items(), key=lambda x: x[1][0], reverse=True)

    def get_folder_stats_sorted(self) -> List[Tuple[str, FileInfo]]:
        """按大小排序的文件夹统计"""
        return sorted(self.folder_stats.items(), key=lambda x: x[1].size, reverse=True)


class FileScanner:
    """文件系统扫描器"""

    def __init__(self):
        self.is_scanning = False
        self.current_scan_thread = None
        self.progress_callback: Optional[Callable[[int, str], None]] = None
        self.finish_callback: Optional[Callable[[ScanResult], None]] = None
        self.error_callback: Optional[Callable[[Exception], None]] = None

    def set_progress_callback(self, callback: Callable[[int, str], None]):
        """设置进度回调函数"""
        self.progress_callback = callback

    def set_finish_callback(self, callback: Callable[[ScanResult], None]):
        """设置完成回调函数"""
        self.finish_callback = callback

    def set_error_callback(self, callback: Callable[[Exception], None]):
        """设置错误回调函数"""
        self.error_callback = callback

    def scan_directory(self, path: str, max_depth: int = 10) -> ScanResult:
        """
        扫描指定目录

        Args:
            path: 要扫描的目录路径
            max_depth: 最大扫描深度

        Returns:
            ScanResult: 扫描结果
        """
        result = ScanResult()
        result.scanned_path = path
        start_time = time.time()

        try:
            path_obj = Path(path)
            if not path_obj.exists():
                raise FileNotFoundError(f"路径不存在: {path}")

            if not path_obj.is_dir():
                raise ValueError(f"路径不是目录: {path}")

            # 递归扫描目录
            self._scan_recursive(path_obj, result, max_depth, 0)

        except Exception as e:
            if self.error_callback:
                self.error_callback(e)
            raise

        finally:
            result.scan_time = time.time() - start_time

        return result

    def scan_directory_async(self, path: str, max_depth: int = 10):
        """异步扫描目录"""
        if self.is_scanning:
            raise RuntimeError("已有扫描任务在进行中")

        def scan_worker():
            try:
                self.is_scanning = True
                result = self.scan_directory(path, max_depth)
                if self.finish_callback:
                    self.finish_callback(result)
            except Exception as e:
                if self.error_callback:
                    self.error_callback(e)
            finally:
                self.is_scanning = False

        self.current_scan_thread = threading.Thread(target=scan_worker)
        self.current_scan_thread.start()

    def stop_scan(self):
        """停止当前扫描"""
        if self.current_scan_thread and self.current_scan_thread.is_alive():
            # 注意：Python 的线程无法被强制停止，这里只是标记停止状态
            self.is_scanning = False

    def _scan_recursive(self, path: Path, result: ScanResult, max_depth: int, current_depth: int):
        """递归扫描目录的内部实现"""
        if current_depth >= max_depth or not self.is_scanning:
            return

        try:
            # 扫描当前目录
            folder_info = FileInfo(path, 0)
            file_count_in_folder = 0

            for item in path.iterdir():
                if not self.is_scanning:
                    break

                try:
                    if item.is_file():
                        # 处理文件
                        file_size = item.stat().st_size
                        result.total_size += file_size
                        result.total_files += 1
                        folder_info.size += file_size
                        file_count_in_folder += 1

                        # 统计扩展名
                        ext = item.suffix.lower() if item.suffix.lower() else "无扩展名"
                        current_size, current_count = result.extension_stats[ext]
                        result.extension_stats[ext] = (current_size + file_size, current_count + 1)

                    elif item.is_dir():
                        # 处理子目录
                        result.total_folders += 1
                        self._scan_recursive(item, result, max_depth, current_depth + 1)

                except (OSError, PermissionError) as e:
                    # 跳过无法访问的文件/目录
                    print(f"跳过 {item}: {e}")
                    continue

            # 添加文件夹统计
            if file_count_in_folder > 0 or current_depth == 0:
                result.folder_stats[str(path)] = folder_info

            # 更新进度
            if self.progress_callback:
                progress = min(100, int((current_depth / max_depth) * 100))
                self.progress_callback(progress, f"扫描: {path.name}")

        except (OSError, PermissionError) as e:
            print(f"无法访问目录 {path}: {e}")


def format_size(size_bytes: int) -> str:
    """格式化文件大小显示"""
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1

    if i == 0:
        return f"{int(size_bytes)} {size_names[i]}"
    else:
        return f"{size_bytes:.1f} {size_names[i]}"


if __name__ == "__main__":
    # 测试代码
    def test_progress(progress, message):
        print(f"进度: {progress}% - {message}")

    def test_finish(result):
        print(f"扫描完成！")
        print(f"总大小: {format_size(result.total_size)}")
        print(f"文件数: {result.total_files}")
        print(f"文件夹数: {result.total_folders}")
        print(f"扫描耗时: {result.scan_time:.2f} 秒")

        print("\n按大小排序的文件夹:")
        for path, info in result.get_folder_stats_sorted()[:10]:
            print(f"  {info.name}: {format_size(info.size)}")

        print("\n按大小排序的文件类型:")
        for ext, (size, count) in result.get_extension_stats_sorted()[:10]:
            print(f"  {ext}: {format_size(size)} ({count} 个文件)")

    def test_error(error):
        print(f"扫描出错: {error}")

    scanner = FileScanner()
    scanner.set_progress_callback(test_progress)
    scanner.set_finish_callback(test_finish)
    scanner.set_error_callback(test_error)

    # 测试扫描当前目录
    test_path = "/Users/shens/Downloads" if os.path.exists("/Users/shens/Downloads") else "."
    scanner.scan_directory_async(test_path)

    # 等待扫描完成
    import time
    while scanner.is_scanning:
        time.sleep(0.1)