"""
图表可视化模块
提供饼图、树状图等数据可视化功能
"""

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as patches
from typing import List, Tuple, Dict
import numpy as np

from ..core.scanner import ScanResult, format_size


class PieChartFrame(ttk.Frame):
    """饼图显示框架"""

    def __init__(self, parent, title: str = "空间占比分析"):
        super().__init__(parent)

        self.title = title
        self.figure = None
        self.canvas = None
        self.setup_ui()

    def setup_ui(self):
        """设置UI界面"""
        # 创建标题标签
        title_label = ttk.Label(self, text=self.title, font=("Arial", 12, "bold"))
        title_label.pack(pady=(0, 10))

        # 创建matplotlib图表
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)

        # 创建画布
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # 显示空图表
        self.show_empty_chart()

    def show_empty_chart(self):
        """显示空图表"""
        self.ax.clear()
        self.ax.text(0.5, 0.5, "暂无数据", ha="center", va="center",
                    transform=self.ax.transAxes, fontsize=12, color="gray")
        self.canvas.draw()

    def update_filetype_pie_chart(self, result: ScanResult, top_n: int = 10):
        """更新文件类型饼图"""
        if not result or result.total_size == 0:
            self.show_empty_chart()
            return

        # 获取前N个最大的文件类型
        filetype_stats = result.get_extension_stats_sorted()[:top_n]

        # 准备数据
        labels = []
        sizes = []
        colors = []

        # 颜色列表
        color_list = plt.cm.Set3(np.linspace(0, 1, len(filetype_stats)))

        for i, (ext, (size, count)) in enumerate(filetype_stats):
            percentage = size / result.total_size
            if percentage < 0.01:  # 小于1%的合并为"其他"
                continue

            labels.append(f"{ext}\n{format_size(size)}\n{count:,} 个文件")
            sizes.append(size)
            colors.append(color_list[i])

        # 如果有小于1%的，计算合并后的"其他"
        total_shown = sum(sizes)
        if total_shown < result.total_size:
            other_size = result.total_size - total_shown
            if other_size > 0:
                labels.append(f"其他\n{format_size(other_size)}")
                sizes.append(other_size)
                colors.append("gray")

        # 绘制饼图
        self.ax.clear()
        wedges, texts, autotexts = self.ax.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 8}
        )

        # 设置标题
        self.ax.set_title(f"文件类型分布\n总大小: {format_size(result.total_size)}",
                         fontsize=10, pad=20)

        # 确保饼图是圆形
        self.ax.axis('equal')

        self.canvas.draw()

    def update_folder_pie_chart(self, result: ScanResult, top_n: int = 8):
        """更新文件夹饼图"""
        if not result or result.total_size == 0:
            self.show_empty_chart()
            return

        # 获取前N个最大的文件夹
        folder_stats = result.get_folder_stats_sorted()[:top_n]

        # 准备数据
        labels = []
        sizes = []
        colors = []

        # 颜色列表
        color_list = plt.cm.Set2(np.linspace(0, 1, len(folder_stats)))

        for i, (path, info) in enumerate(folder_stats):
            percentage = info.size / result.total_size
            if percentage < 0.01:  # 小于1%的跳过
                continue

            # 截断过长的文件夹名称
            folder_name = info.name
            if len(folder_name) > 15:
                folder_name = folder_name[:12] + "..."

            labels.append(f"{folder_name}\n{format_size(info.size)}")
            sizes.append(info.size)
            colors.append(color_list[i])

        if not sizes:
            self.show_empty_chart()
            return

        # 绘制饼图
        self.ax.clear()
        wedges, texts, autotexts = self.ax.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 8}
        )

        # 设置标题
        self.ax.set_title(f"文件夹大小分布\n总大小: {format_size(result.total_size)}",
                         fontsize=10, pad=20)

        # 确保饼图是圆形
        self.ax.axis('equal')

        self.canvas.draw()


class TreeMapFrame(ttk.Frame):
    """树状图显示框架"""

    def __init__(self, parent, title: str = "空间分布图"):
        super().__init__(parent)

        self.title = title
        self.figure = None
        self.canvas = None
        self.setup_ui()

    def setup_ui(self):
        """设置UI界面"""
        # 创建标题标签
        title_label = ttk.Label(self, text=self.title, font=("Arial", 12, "bold"))
        title_label.pack(pady=(0, 10))

        # 创建matplotlib图表
        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)

        # 创建画布
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # 显示空图表
        self.show_empty_chart()

    def show_empty_chart(self):
        """显示空图表"""
        self.ax.clear()
        self.ax.text(0.5, 0.5, "暂无数据", ha="center", va="center",
                    transform=self.ax.transAxes, fontsize=12, color="gray")
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.canvas.draw()

    def update_treemap(self, data: List[Tuple[str, int]], total_size: int,
                      title: str = None):
        """更新树状图"""
        if not data or total_size == 0:
            self.show_empty_chart()
            return

        self.ax.clear()

        # 简化的树状图实现（矩形面积图）
        self._create_simple_treemap(data, total_size)

        # 设置标题
        if title:
            self.ax.set_title(title, fontsize=10, pad=20)
        else:
            self.ax.set_title(f"空间分布图\n总大小: {format_size(total_size)}",
                             fontsize=10, pad=20)

        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.ax.axis('off')
        self.canvas.draw()

    def _create_simple_treemap(self, data: List[Tuple[str, int]], total_size: int):
        """创建简化的树状图"""
        # 按大小排序
        data = sorted(data, key=lambda x: x[1], reverse=True)

        # 颜色列表
        colors = plt.cm.Set3(np.linspace(0, 1, len(data)))

        # 使用简单的行列布局
        cols = 4  # 列数
        rows = (len(data) + cols - 1) // cols  # 行数

        cell_width = 1.0 / cols
        cell_height = 1.0 / rows

        for i, (name, size) in enumerate(data):
            if size == 0:
                continue

            row = i // cols
            col = i % cols

            x = col * cell_width
            y = 1.0 - (row + 1) * cell_height

            # 计算相对大小来调整矩形尺寸
            size_ratio = size / max(item[1] for item in data) if data else 1
            adjusted_width = cell_width * (0.3 + 0.7 * size_ratio)
            adjusted_height = cell_height * (0.3 + 0.7 * size_ratio)

            # 居中矩形
            x += (cell_width - adjusted_width) / 2
            y += (cell_height - adjusted_height) / 2

            # 绘制矩形
            rect = patches.Rectangle(
                (x, y), adjusted_width, adjusted_height,
                linewidth=1, edgecolor='black', facecolor=colors[i], alpha=0.7
            )
            self.ax.add_patch(rect)

            # 添加标签
            percentage = (size / total_size * 100) if total_size > 0 else 0

            # 截断过长的名称
            display_name = name
            if len(display_name) > 12:
                display_name = display_name[:9] + "..."

            label_text = f"{display_name}\n{format_size(size)}\n{percentage:.1f}%"

            # 计算文本位置
            text_x = x + adjusted_width / 2
            text_y = y + adjusted_height / 2

            self.ax.text(
                text_x, text_y, label_text,
                ha='center', va='center', fontsize=8, wrap=True
            )

    def update_filetype_treemap(self, result: ScanResult, top_n: int = 12):
        """更新文件类型树状图"""
        if not result or result.total_size == 0:
            self.show_empty_chart()
            return

        filetype_stats = result.get_extension_stats_sorted()[:top_n]
        data = [(ext, size) for ext, (size, count) in filetype_stats if size > 0]

        self.update_treemap(
            data,
            result.total_size,
            f"文件类型树状图\n总大小: {format_size(result.total_size)}"
        )

    def update_folder_treemap(self, result: ScanResult, top_n: int = 12):
        """更新文件夹树状图"""
        if not result or result.total_size == 0:
            self.show_empty_chart()
            return

        folder_stats = result.get_folder_stats_sorted()[:top_n]
        data = [(info.name, info.size) for path, info in folder_stats if info.size > 0]

        self.update_treemap(
            data,
            result.total_size,
            f"文件夹树状图\n总大小: {format_size(result.total_size)}"
        )


class ChartsWindow:
    """图表窗口类"""

    def __init__(self, parent, scan_result: ScanResult):
        self.parent = parent
        self.scan_result = scan_result
        self.window = None

        self.setup_window()

    def setup_window(self):
        """设置图表窗口"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("详细分析图表")
        self.window.geometry("1000x700")
        self.window.transient(self.parent)

        # 创建笔记本控件用于多个图表页面
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 文件类型分析页面
        filetype_frame = ttk.Frame(notebook)
        notebook.add(filetype_frame, text="文件类型分析")

        # 文件夹分析页面
        folder_frame = ttk.Frame(notebook)
        notebook.add(folder_frame, text="文件夹分析")

        # 在文件类型页面创建饼图和树状图
        filetype_pane = ttk.PanedWindow(filetype_frame, orient=tk.HORIZONTAL)
        filetype_pane.pack(fill=tk.BOTH, expand=True)

        filetype_pie = PieChartFrame(filetype_pane, "文件类型饼图")
        filetype_pane.add(filetype_pie, weight=1)

        filetype_treemap = TreeMapFrame(filetype_pane, "文件类型树状图")
        filetype_pane.add(filetype_treemap, weight=1)

        # 在文件夹页面创建饼图和树状图
        folder_pane = ttk.PanedWindow(folder_frame, orient=tk.HORIZONTAL)
        folder_pane.pack(fill=tk.BOTH, expand=True)

        folder_pie = PieChartFrame(folder_pane, "文件夹饼图")
        folder_pane.add(folder_pie, weight=1)

        folder_treemap = TreeMapFrame(folder_pane, "文件夹树状图")
        folder_pane.add(folder_treemap, weight=1)

        # 更新图表
        if self.scan_result:
            filetype_pie.update_filetype_pie_chart(self.scan_result)
            filetype_treemap.update_filetype_treemap(self.scan_result)
            folder_pie.update_folder_pie_chart(self.scan_result)
            folder_treemap.update_folder_treemap(self.scan_result)

        # 添加关闭按钮
        button_frame = ttk.Frame(self.window)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        ttk.Button(
            button_frame,
            text="关闭",
            command=self.window.destroy
        ).pack(side=tk.RIGHT)

        # 添加刷新按钮
        ttk.Button(
            button_frame,
            text="刷新图表",
            command=self.refresh_charts
        ).pack(side=tk.RIGHT, padx=(0, 10))

    def refresh_charts(self):
        """刷新所有图表"""
        if not self.scan_result:
            return

        # 这里可以重新获取数据并更新图表
        pass

    def show(self):
        """显示窗口"""
        self.window.grab_set()  # 模态窗口
        self.window.focus_set()


if __name__ == "__main__":
    # 测试代码
    import tkinter as tk
    from ..core.scanner import ScanResult

    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口

    # 创建测试数据
    test_result = ScanResult()
    test_result.total_size = 1024 * 1024 * 100  # 100MB
    test_result.total_files = 1000
    test_result.total_folders = 50

    # 添加测试的文件类型数据
    test_result.extension_stats = {
        ".mp4": (50 * 1024 * 1024, 10),  # 50MB, 10个文件
        ".jpg": (20 * 1024 * 1024, 100),  # 20MB, 100个文件
        ".pdf": (10 * 1024 * 1024, 50),   # 10MB, 50个文件
        ".txt": (1 * 1024 * 1024, 500),   # 1MB, 500个文件
    }

    # 显示图表窗口
    charts_window = ChartsWindow(root, test_result)
    charts_window.show()

    root.mainloop()