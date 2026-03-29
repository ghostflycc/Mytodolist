"""
侧边栏导航组件
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional
from src.config import VIEW_DAILY, VIEW_WEEKLY, VIEW_MONTHLY, VIEW_LIST, VIEW_LABELS


class Sidebar(ttk.Frame):
    """侧边栏"""

    def __init__(self, parent, on_view_change: Optional[Callable] = None, **kwargs):
        """
        初始化侧边栏

        Args:
            parent: 父容器
            on_view_change: 视图切换回调
        """
        super().__init__(parent, **kwargs)
        self.on_view_change = on_view_change
        self.current_view = tk.StringVar(value=VIEW_DAILY)

        self.setup_ui()

    def setup_ui(self):
        """设置 UI"""
        self.configure(width=200, padding=(0, 10, 10, 0))

        # 应用标题
        title_label = ttk.Label(
            self,
            text="📋 MyTodo",
            font=("Microsoft YaHei UI", 16, "bold")
        )
        title_label.pack(pady=(0, 20))

        # 快速统计
        self.stats_frame = ttk.LabelFrame(self, text="今日任务", padding=10)
        self.stats_frame.pack(fill=tk.X, pady=(0, 20))

        self.total_label = ttk.Label(self.stats_frame, text="总计: 0", font=("Microsoft YaHei UI", 9))
        self.total_label.pack(anchor=tk.W)

        self.pending_label = ttk.Label(self.stats_frame, text="待办: 0", font=("Microsoft YaHei UI", 9))
        self.pending_label.pack(anchor=tk.W)

        self.completed_label = ttk.Label(self.stats_frame, text="已完成: 0", font=("Microsoft YaHei UI", 9))
        self.completed_label.pack(anchor=tk.W)

        # 导航菜单
        nav_frame = ttk.LabelFrame(self, text="视图", padding=10)
        nav_frame.pack(fill=tk.X, pady=(0, 20))

        for view_key, view_label in VIEW_LABELS.items():
            view_name = view_key
            rb = ttk.Radiobutton(
                nav_frame,
                text=view_label,
                value=view_name,
                variable=self.current_view,
                command=lambda v=view_name: self._on_view_change(v)
            )
            rb.pack(anchor=tk.W, pady=2)

        # 添加任务按钮
        add_btn = ttk.Button(
            self,
            text="+ 新建任务",
            command=self._on_add_task
        )
        add_btn.pack(fill=tk.X, pady=(0, 10))

        # 筛选选项
        filter_frame = ttk.LabelFrame(self, text="筛选", padding=10)
        filter_frame.pack(fill=tk.X, pady=(0, 20))

        self.status_filter_var = tk.StringVar(value="all")
        ttk.Label(filter_frame, text="状态:").pack(anchor=tk.W)
        status_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.status_filter_var,
            values=["all", "pending", "in_progress", "completed"],
            state="readonly"
        )
        status_cb.pack(fill=tk.X, pady=(5, 10))
        status_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter_change())

        self.priority_filter_var = tk.StringVar(value="all")
        ttk.Label(filter_frame, text="优先级:").pack(anchor=tk.W)
        priority_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.priority_filter_var,
            values=["all", "high", "medium", "low"],
            state="readonly"
        )
        priority_cb.pack(fill=tk.X, pady=(5, 0))
        priority_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter_change())

    def _on_view_change(self, view_name: str):
        """视图切换"""
        if self.on_view_change:
            self.on_view_change(view_name)

    def set_add_task_callback(self, callback):
        """设置添加任务回调"""
        self._on_add_task_callback = callback

    def _on_add_task(self):
        """添加任务"""
        if hasattr(self, '_on_add_task_callback'):
            self._on_add_task_callback()

    def _on_filter_change(self):
        """筛选变化"""
        # 这个方法会被主窗口覆盖
        pass

    def update_stats(self, total: int, pending: int, completed: int):
        """更新统计信息"""
        self.total_label.configure(text=f"总计: {total}")
        self.pending_label.configure(text=f"待办: {pending}")
        self.completed_label.configure(text=f"已完成: {completed}")

    def set_view(self, view_name: str):
        """设置当前视图"""
        self.current_view.set(view_name)
