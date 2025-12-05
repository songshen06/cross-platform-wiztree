"""
主窗口模块
实现应用程序的主要用户界面
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import platform
import subprocess
from pathlib import Path

from ..core.scanner import FileScanner, ScanResult, format_size
from .charts import ChartsWindow


class MainWindow:
    """主窗口类"""

    def __init__(self):
        self.root = None
        self.scanner = FileScanner()
        self.current_scan_result = None
        self.current_directory = ""

        # 设置扫描器回调
        self.scanner.set_progress_callback(self.on_scan_progress)
        self.scanner.set_finish_callback(self.on_scan_finish)
        self.scanner.set_error_callback(self.on_scan_error)

        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        self.root = tk.Tk()

        # 根据平台设置标题
        if platform.system() == "Windows":
            title = "Windows WizTree - 磁盘空间分析工具"
        elif platform.system() == "Darwin":
            title = "macOS WizTree - 磁盘空间分析工具"
        else:
            title = "Cross-Platform WizTree - 磁盘空间分析工具"

        self.root.title(title)
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)

        # 设置图标（如果有的话）
        try:
            # self.root.iconbitmap("icon.icns")  # macOS 需要的格式
            pass
        except:
            pass

        # 创建主框架
        self.create_main_frame()
        self.create_toolbar()
        self.create_status_bar()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_main_frame(self):
        """创建主框架"""
        # 主容器
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 左右分栏
        self.paned_window = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)

        # 左侧：文件夹视图
        left_frame = ttk.LabelFrame(self.paned_window, text="文件夹分析", padding=10)
        self.paned_window.add(left_frame, weight=1)

        # 右侧：文件类型视图
        right_frame = ttk.LabelFrame(self.paned_window, text="文件类型分析", padding=10)
        self.paned_window.add(right_frame, weight=1)

        # 创建文件夹树状视图
        self.create_folder_view(left_frame)

        # 创建文件类型视图
        self.create_filetype_view(right_frame)

    def create_folder_view(self, parent):
        """创建文件夹视图"""
        # 文件夹树状视图
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        # 创建树状视图
        columns = ("size", "files", "percentage")
        self.folder_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="tree headings",
            selectmode="browse"
        )

        # 设置列标题
        self.folder_tree.heading("#0", text="文件夹名称")
        self.folder_tree.heading("size", text="大小")
        self.folder_tree.heading("files", text="文件数")
        self.folder_tree.heading("percentage", text="占比")

        # 设置列宽
        self.folder_tree.column("#0", width=300, minwidth=150)
        self.folder_tree.column("size", width=120, minwidth=80)
        self.folder_tree.column("files", width=80, minwidth=60)
        self.folder_tree.column("percentage", width=80, minwidth=60)

        # 添加滚动条
        folder_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.folder_tree.yview)
        self.folder_tree.configure(yscrollcommand=folder_scrollbar.set)

        # 布局
        self.folder_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        folder_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.folder_tree.bind("<Double-1>", self.on_folder_double_click)

    def create_filetype_view(self, parent):
        """创建文件类型视图"""
        # 文件类型列表视图
        filetype_frame = ttk.Frame(parent)
        filetype_frame.pack(fill=tk.BOTH, expand=True)

        # 创建树状视图用于文件类型
        columns = ("size", "count", "percentage")
        self.filetype_tree = ttk.Treeview(
            filetype_frame,
            columns=columns,
            show="tree headings",
            selectmode="browse"
        )

        # 设置列标题
        self.filetype_tree.heading("#0", text="文件类型")
        self.filetype_tree.heading("size", text="总大小")
        self.filetype_tree.heading("count", text="文件数量")
        self.filetype_tree.heading("percentage", text="占比")

        # 设置列宽
        self.filetype_tree.column("#0", width=150, minwidth=100)
        self.filetype_tree.column("size", width=120, minwidth=80)
        self.filetype_tree.column("count", width=100, minwidth=60)
        self.filetype_tree.column("percentage", width=80, minwidth=60)

        # 添加滚动条
        filetype_scrollbar = ttk.Scrollbar(filetype_frame, orient=tk.VERTICAL, command=self.filetype_tree.yview)
        self.filetype_tree.configure(yscrollcommand=filetype_scrollbar.set)

        # 布局
        self.filetype_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        filetype_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 绑定双击事件
        self.filetype_tree.bind("<Double-1>", self.on_filetype_double_click)

    def create_toolbar(self):
        """创建工具栏"""
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=10, pady=(0, 10))

        # 选择文件夹按钮
        ttk.Button(
            toolbar,
            text="选择文件夹",
            command=self.select_directory
        ).pack(side=tk.LEFT, padx=(0, 10))

        # 当前路径显示
        self.path_var = tk.StringVar(value="🔍 请点击上方按钮选择要分析的文件夹")
        self.path_label = ttk.Label(toolbar, textvariable=self.path_var, foreground="blue")
        self.path_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 查看图表按钮
        self.chart_button = ttk.Button(
            toolbar,
            text="查看图表",
            command=self.show_charts,
            state=tk.DISABLED
        )
        self.chart_button.pack(side=tk.RIGHT, padx=(10, 10))

        # 刷新按钮
        self.refresh_button = ttk.Button(
            toolbar,
            text="刷新",
            command=self.refresh_scan,
            state=tk.DISABLED
        )
        self.refresh_button.pack(side=tk.RIGHT, padx=(10, 0))

    def create_status_bar(self):
        """创建状态栏"""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=(0, 10))

        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            status_frame,
            variable=self.progress_var,
            mode="determinate"
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        # 状态标签
        self.status_var = tk.StringVar(value="就绪")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var)
        self.status_label.pack(side=tk.RIGHT)

    def select_directory(self):
        """选择要扫描的目录"""
        directory = filedialog.askdirectory(
            title="选择要分析的文件夹",
            initialdir=self.current_directory or "/Users"
        )

        if directory:
            self.current_directory = directory
            self.path_var.set(directory)
            self.path_label.config(foreground="black")
            self.start_scan()

    def start_scan(self):
        """开始扫描"""
        if not self.current_directory:
            messagebox.showwarning("警告", "请先选择一个文件夹")
            return

        # 清空现有数据
        self.clear_tree_views()

        # 更新UI状态
        self.refresh_button.config(state=tk.DISABLED)
        self.chart_button.config(state=tk.DISABLED)
        self.status_var.set("正在扫描...")
        self.progress_var.set(0)

        # 开始异步扫描
        try:
            self.scanner.scan_directory_async(self.current_directory)
        except Exception as e:
            messagebox.showerror("错误", f"开始扫描失败: {e}")

    def refresh_scan(self):
        """刷新当前扫描"""
        if self.current_directory:
            self.start_scan()

    def clear_tree_views(self):
        """清空树状视图"""
        for item in self.folder_tree.get_children():
            self.folder_tree.delete(item)

        for item in self.filetype_tree.get_children():
            self.filetype_tree.delete(item)

    def on_scan_progress(self, progress: int, message: str):
        """扫描进度回调"""
        self.root.after(0, lambda: self.update_progress(progress, message))

    def on_scan_finish(self, result: ScanResult):
        """扫描完成回调"""
        self.root.after(0, lambda: self.update_results(result))

    def on_scan_error(self, error: Exception):
        """扫描错误回调"""
        self.root.after(0, lambda: self.show_error(error))

    def update_progress(self, progress: int, message: str):
        """更新进度显示"""
        self.progress_var.set(progress)
        self.status_var.set(message)

    def update_results(self, result: ScanResult):
        """更新结果显示"""
        self.current_scan_result = result

        # 更新状态栏
        self.status_var.set(
            f"扫描完成 - {result.total_files:,} 个文件, "
            f"{result.total_folders:,} 个文件夹, "
            f"总大小 {format_size(result.total_size)}, "
            f"耗时 {result.scan_time:.1f} 秒"
        )
        self.progress_var.set(100)
        self.refresh_button.config(state=tk.NORMAL)
        self.chart_button.config(state=tk.NORMAL)

        # 更新文件夹视图
        self.update_folder_view(result)

        # 更新文件类型视图
        self.update_filetype_view(result)

    def update_folder_view(self, result: ScanResult):
        """更新文件夹视图"""
        for path, info in result.get_folder_stats_sorted():
            percentage = (info.size / result.total_size * 100) if result.total_size > 0 else 0

            # 获取相对路径显示
            display_path = path.replace(result.scanned_path, "") or Path(path).name
            if display_path.startswith("/"):
                display_path = display_path[1:]

            self.folder_tree.insert(
                "",
                tk.END,
                text=display_path or Path(path).name,
                values=(
                    format_size(info.size),
                    f"{info.size:,}",  # 这里应该计算文件数，暂时用大小代替
                    f"{percentage:.1f}%"
                )
            )

    def update_filetype_view(self, result: ScanResult):
        """更新文件类型视图"""
        for ext, (size, count) in result.get_extension_stats_sorted():
            percentage = (size / result.total_size * 100) if result.total_size > 0 else 0

            self.filetype_tree.insert(
                "",
                tk.END,
                text=ext,
                values=(
                    format_size(size),
                    f"{count:,}",
                    f"{percentage:.1f}%"
                )
            )

    def show_error(self, error: Exception):
        """显示错误信息"""
        messagebox.showerror("扫描错误", f"扫描过程中发生错误: {error}")
        self.status_var.set("扫描失败")
        self.refresh_button.config(state=tk.NORMAL)
        self.chart_button.config(state=tk.NORMAL)

    def on_folder_double_click(self, event):
        """文件夹双击事件处理"""
        selection = self.folder_tree.selection()
        if not selection:
            return

        item = self.folder_tree.item(selection[0])
        folder_name = item["text"]

        # 重新构建完整路径
        full_path = Path(self.current_directory) / folder_name if folder_name else Path(self.current_directory)

        if full_path.exists() and full_path.is_dir():
            self.open_in_finder(full_path)

    def on_filetype_double_click(self, event):
        """文件类型双击事件处理"""
        selection = self.filetype_tree.selection()
        if not selection or not self.current_scan_result:
            return

        item = self.filetype_tree.item(selection[0])
        file_extension = item["text"]

        # 显示该类型文件的详细信息
        self.show_filetype_details(file_extension)

    def show_filetype_details(self, file_extension: str):
        """显示特定文件类型的详细信息"""
        if not self.current_scan_result:
            return

        stats = self.current_scan_result.extension_stats.get(file_extension)
        if not stats:
            return

        size, count = stats
        percentage = (size / self.current_scan_result.total_size * 100) if self.current_scan_result.total_size > 0 else 0

        detail_message = f"""文件类型: {file_extension}
文件数量: {count:,} 个
总大小: {format_size(size)}
占比: {percentage:.1f}%
平均大小: {format_size(size // count) if count > 0 else 0}

是否要在 Finder 中显示所有 {file_extension} 文件？"""

        result = messagebox.askyesno(
            f"文件类型详情 - {file_extension}",
            detail_message
        )

        if result:
            self.show_files_in_finder(file_extension)

    def show_files_in_finder(self, file_extension: str):
        """在文件管理器中显示特定类型的文件"""
        if not self.current_directory:
            return

        try:
            if platform.system() == "Darwin":  # macOS
                # 使用 mdfind 查找特定类型的文件
                if file_extension != "无扩展名":
                    search_query = f"kMDItemDisplayName == '*{file_extension}'"
                    # 使用 spotlight 搜索
                    apple_script = f'''
                    tell application "Finder"
                        activate
                        search for "{file_extension}" in container "{self.current_directory}"
                    end tell
                    '''
                    subprocess.run(["osascript", "-e", apple_script], check=True)
                else:
                    # 对于无扩展名的文件，直接打开文件夹
                    subprocess.run(["open", self.current_directory], check=True)

            elif platform.system() == "Windows":  # Windows
                # 使用 Windows 搜索
                if file_extension != "无扩展名":
                    # 打开文件资源管理器并搜索特定类型的文件
                    import urllib.parse
                    search_path = f"search:query=*{file_extension}&crumb=location:{self.current_directory}"
                    subprocess.run(["explorer", search_path], check=True)
                else:
                    # 对于无扩展名的文件，直接打开文件夹
                    subprocess.run(["explorer", self.current_directory], check=True)

            else:  # Linux
                # 其他系统直接打开文件夹
                subprocess.run(["xdg-open", self.current_directory], check=True)

        except subprocess.CalledProcessError as e:
            messagebox.showerror("错误", f"无法搜索文件: {e}")
        except Exception as e:
            messagebox.showerror("错误", f"操作失败: {e}")

    def open_in_finder(self, path: Path):
        """在文件管理器中打开指定路径"""
        try:
            if platform.system() == "Darwin":  # macOS
                subprocess.run(["open", str(path)], check=True)
            elif platform.system() == "Windows":
                subprocess.run(["explorer", str(path)], check=True)
            elif platform.system() == "Linux":
                subprocess.run(["xdg-open", str(path)], check=True)
        except subprocess.CalledProcessError as e:
            messagebox.showerror("错误", f"无法打开文件夹: {e}")

    def show_charts(self):
        """显示详细图表窗口"""
        if not self.current_scan_result:
            messagebox.showwarning("提示", "请先完成文件扫描")
            return

        try:
            charts_window = ChartsWindow(self.root, self.current_scan_result)
            charts_window.show()
        except Exception as e:
            messagebox.showerror("错误", f"无法显示图表: {e}")

    def on_closing(self):
        """窗口关闭事件处理"""
        if self.scanner.is_scanning:
            if messagebox.askokcancel("确认", "扫描正在进行中，确定要退出吗？"):
                self.scanner.stop_scan()
                self.root.destroy()
        else:
            self.root.destroy()

    def run(self):
        """运行应用程序"""
        self.root.mainloop()


if __name__ == "__main__":
    app = MainWindow()
    app.run()