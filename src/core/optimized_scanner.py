"""
优化的文件系统扫描器
提供更好的性能，适用于大型文件夹扫描
"""

import os
import threading
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Callable, Set
from collections import defaultdict, deque
import time
import queue
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, as_completed

from .scanner import FileInfo, ScanResult, format_size


class OptimizedFileScanner:
    """优化的文件系统扫描器"""

    def __init__(self, use_multiprocessing: bool = True, max_workers: int = None):
        self.is_scanning = False
        self.use_multiprocessing = use_multiprocessing and mp.cpu_count() > 1
        self.max_workers = max_workers or min(8, mp.cpu_count()) if self.use_multiprocessing else 1

        # 回调函数
        self.progress_callback: Optional[Callable[[int, str], None]] = None
        self.finish_callback: Optional[Callable[[ScanResult], None]] = None
        self.error_callback: Optional[Callable[[Exception], None]] = None

        # 扫描配置
        self.min_file_size = 0  # 最小文件大小过滤
        self.exclude_dirs = {'.git', '__pycache__', 'node_modules', '.vscode', '.idea'}
        self.exclude_files = {'.DS_Store', 'Thumbs.db', 'desktop.ini'}

    def set_progress_callback(self, callback: Callable[[int, str], None]):
        """设置进度回调函数"""
        self.progress_callback = callback

    def set_finish_callback(self, callback: Callable[[ScanResult], None]):
        """设置完成回调函数"""
        self.finish_callback = callback

    def set_error_callback(self, callback: Callable[[Exception], None]):
        """设置错误回调函数"""
        self.error_callback = callback

    def set_filters(self, min_file_size: int = 0,
                   exclude_dirs: Set[str] = None,
                   exclude_files: Set[str] = None):
        """设置扫描过滤器"""
        self.min_file_size = min_file_size
        if exclude_dirs:
            self.exclude_dirs.update(exclude_dirs)
        if exclude_files:
            self.exclude_files.update(exclude_files)

    def scan_directory(self, path: str, max_depth: int = 10,
                      fast_mode: bool = True) -> ScanResult:
        """
        扫描指定目录

        Args:
            path: 要扫描的目录路径
            max_depth: 最大扫描深度
            fast_mode: 快速模式，跳过一些不必要的统计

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

            if self.use_multiprocessing and not fast_mode:
                result = self._scan_parallel(path_obj, result, max_depth)
            else:
                result = self._scan_sequential(path_obj, result, max_depth, fast_mode)

        except Exception as e:
            if self.error_callback:
                self.error_callback(e)
            raise

        finally:
            result.scan_time = time.time() - start_time

        return result

    def scan_directory_async(self, path: str, max_depth: int = 10,
                           fast_mode: bool = True):
        """异步扫描目录"""
        if self.is_scanning:
            raise RuntimeError("已有扫描任务在进行中")

        def scan_worker():
            try:
                self.is_scanning = True
                result = self.scan_directory(path, max_depth, fast_mode)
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
        self.is_scanning = False

    def _scan_sequential(self, path: Path, result: ScanResult,
                        max_depth: int, fast_mode: bool) -> ScanResult:
        """顺序扫描目录"""
        visited_dirs = set()
        scan_queue = deque([(path, 0)])
        processed_count = 0
        total_estimated = 1000  # 估计的文件总数，用于进度计算

        while scan_queue and self.is_scanning:
            current_path, depth = scan_queue.popleft()

            if depth >= max_depth:
                continue

            try:
                # 获取目录项
                dir_entries = list(current_path.iterdir())
                folder_info = FileInfo(current_path, 0)
                file_count = 0

                for item in dir_entries:
                    if not self.is_scanning:
                        break

                    try:
                        if item.is_file():
                            # 检查是否应该跳过
                            if item.name in self.exclude_files:
                                continue

                            file_size = item.stat().st_size
                            if file_size < self.min_file_size:
                                continue

                            # 更新统计
                            result.total_size += file_size
                            result.total_files += 1
                            folder_info.size += file_size
                            file_count += 1
                            processed_count += 1

                            # 统计扩展名
                            ext = item.suffix.lower() if item.suffix.lower() else "无扩展名"
                            if ext not in result.extension_stats:
                                result.extension_stats[ext] = (0, 0)
                            current_size, current_count = result.extension_stats[ext]
                            result.extension_stats[ext] = (current_size + file_size, current_count + 1)

                        elif item.is_dir() and item.name not in self.exclude_dirs:
                            result.total_folders += 1
                            abs_path = str(item.resolve())
                            if abs_path not in visited_dirs:
                                visited_dirs.add(abs_path)
                                scan_queue.append((item, depth + 1))

                    except (OSError, PermissionError) as e:
                        continue

                # 添加文件夹统计（如果包含文件或者是根目录）
                if file_count > 0 or depth == 0:
                    result.folder_stats[str(current_path)] = folder_info

                # 更新进度
                if processed_count % 100 == 0 and self.progress_callback:
                    progress = min(100, int((processed_count / max(total_estimated, processed_count)) * 100))
                    self.progress_callback(progress, f"已扫描 {processed_count:,} 个文件: {current_path.name}")

            except (OSError, PermissionError):
                continue

        return result

    def _scan_parallel(self, path: Path, result: ScanResult,
                      max_depth: int) -> ScanResult:
        """并行扫描目录（多线程）"""
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 首先收集所有目录
            all_dirs = self._collect_directories(path, max_depth)

            if not all_dirs:
                return result

            # 并行处理每个目录
            futures = []
            for dir_path in all_dirs:
                future = executor.submit(self._process_single_directory, dir_path)
                futures.append(future)

            # 收集结果
            processed_count = 0
            for future in as_completed(futures):
                if not self.is_scanning:
                    break

                try:
                    dir_result = future.result(timeout=30)  # 30秒超时
                    if dir_result:
                        # 合并结果
                        result.total_size += dir_result['total_size']
                        result.total_files += dir_result['total_files']
                        result.total_folders += dir_result['total_folders']

                        # 合并扩展名统计
                        for ext, (size, count) in dir_result['extension_stats'].items():
                            if ext not in result.extension_stats:
                                result.extension_stats[ext] = (0, 0)
                            current_size, current_count = result.extension_stats[ext]
                            result.extension_stats[ext] = (current_size + size, current_count + count)

                        # 添加文件夹统计
                        if dir_result['folder_size'] > 0:
                            folder_info = FileInfo(dir_result['path'], dir_result['folder_size'])
                            result.folder_stats[str(dir_result['path'])] = folder_info

                        processed_count += 1

                        # 更新进度
                        if self.progress_callback:
                            progress = int((processed_count / len(all_dirs)) * 100)
                            self.progress_callback(progress, f"已处理 {processed_count}/{len(all_dirs)} 个目录")

                except Exception as e:
                    continue

        return result

    def _collect_directories(self, path: Path, max_depth: int) -> List[Path]:
        """收集所有需要扫描的目录"""
        dirs = []
        visited = set()
        scan_queue = deque([(path, 0)])

        while scan_queue:
            current_path, depth = scan_queue.popleft()

            if depth >= max_depth:
                continue

            try:
                abs_path = str(current_path.resolve())
                if abs_path in visited:
                    continue
                visited.add(abs_path)

                dirs.append(current_path)

                for item in current_path.iterdir():
                    if item.is_dir() and item.name not in self.exclude_dirs:
                        scan_queue.append((item, depth + 1))

            except (OSError, PermissionError):
                continue

        return dirs

    def _process_single_directory(self, dir_path: Path) -> Optional[Dict]:
        """处理单个目录"""
        try:
            total_size = 0
            file_count = 0
            extension_stats = defaultdict(lambda: (0, 0))
            folder_size = 0

            for item in dir_path.iterdir():
                if not self.is_scanning:
                    return None

                try:
                    if item.is_file():
                        if item.name in self.exclude_files:
                            continue

                        file_size = item.stat().st_size
                        if file_size < self.min_file_size:
                            continue

                        total_size += file_size
                        file_count += 1
                        folder_size += file_size

                        ext = item.suffix.lower() if item.suffix.lower() else "无扩展名"
                        current_size, current_count = extension_stats[ext]
                        extension_stats[ext] = (current_size + file_size, current_count + 1)

                except (OSError, PermissionError):
                    continue

            return {
                'path': dir_path,
                'total_size': total_size,
                'total_files': file_count,
                'total_folders': 0,  # 这里不统计子目录
                'folder_size': folder_size,
                'extension_stats': dict(extension_stats)
            }

        except (OSError, PermissionError):
            return None


# 便捷函数
def quick_scan(path: str, fast_mode: bool = True) -> ScanResult:
    """快速扫描目录"""
    scanner = OptimizedFileScanner()

    # 设置一些默认的过滤器来提高速度
    scanner.set_filters(
        min_file_size=1024,  # 忽略小于1KB的文件
        exclude_dirs={'.git', '__pycache__', 'node_modules', '.vscode', '.idea', 'venv', 'env'}
    )

    return scanner.scan_directory(path, fast_mode=fast_mode)


if __name__ == "__main__":
    # 测试代码
    import sys

    def test_progress(progress, message):
        print(f"进度: {progress}% - {message}")

    def test_finish(result):
        print(f"扫描完成！")
        print(f"总大小: {format_size(result.total_size)}")
        print(f"文件数: {result.total_files}")
        print(f"文件夹数: {result.total_folders}")
        print(f"扫描耗时: {result.scan_time:.2f} 秒")

    def test_error(error):
        print(f"扫描出错: {error}")

    scanner = OptimizedFileScanner()
    scanner.set_progress_callback(test_progress)
    scanner.set_finish_callback(test_finish)
    scanner.set_error_callback(test_error)

    # 测试扫描当前目录
    test_path = sys.argv[1] if len(sys.argv) > 1 else "."
    print(f"开始扫描: {test_path}")

    result = scanner.scan_directory(test_path, fast_mode=True)