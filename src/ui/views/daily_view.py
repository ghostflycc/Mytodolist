"""
日视图
"""
import tkinter as tk
from tkinter import ttk
from datetime import date, datetime, timedelta
from typing import List, Optional, Callable
from src.models import Task
from src.config import STATUS_LABELS, PRIORITY_LABELS


class DailyView(ttk.Frame):
    """日视图"""

    def __init__(self, parent, data_manager, **kwargs):
        """
        初始化日视图

        Args:
            parent: 父容器
            data_manager: 数据管理器
        """
        super().__init__(parent, **kwargs)
        self.data_manager = data_manager
        self.current_date = date.today()
        self.task_cards = {}

        # 回调函数
        self.on_task_edit: Optional[Callable] = None
        self.on_task_complete: Optional[Callable] = None
        self.on_task_delete: Optional[Callable] = None

        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        """设置 UI"""
        # 顶部工具栏
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        # 上一日按钮
        ttk.Button(
            toolbar,
            text="◀",
            command=self._prev_day,
            width=5
        ).pack(side=tk.LEFT, padx=(0, 5))

        # 日期标签
        self.date_label = ttk.Label(
            toolbar,
            text="",
            font=("Microsoft YaHei UI", 14, "bold")
        )
        self.date_label.pack(side=tk.LEFT, padx=5)

        # 下一日按钮
        ttk.Button(
            toolbar,
            text="▶",
            command=self._next_day,
            width=5
        ).pack(side=tk.LEFT, padx=5)

        # 今天按钮
        ttk.Button(
            toolbar,
            text="今天",
            command=self._go_today
        ).pack(side=tk.LEFT, padx=(5, 0))

        # 任务列表容器
        list_frame = ttk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True)

        # 滚动条和画布
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        canvas = tk.Canvas(list_frame, yscrollcommand=scrollbar.set, bg="#f5f5f5")
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=canvas.yview)

        # 任务列表容器（放在canvas中）
        self.tasks_container = tk.Frame(canvas, bg="#f5f5f5")
        canvas_window = canvas.create_window((0, 0), window=self.tasks_container, anchor="nw")

        # 更新滚动区域
        self.tasks_container.bind("<Configure>", lambda e: canvas.config(scrollregion=canvas.bbox("all")))

    def refresh(self):
        """刷新视图"""
        self.date_label.configure(text=self._format_date(self.current_date))
        self._load_tasks()

    def _format_date(self, target_date: date) -> str:
        """格式化日期"""
        today = date.today()
        if target_date == today:
            return f"{target_date.strftime('%Y年%m月%d日')} (今天)"
        tomorrow = today + timedelta(days=1)
        if target_date == tomorrow:
            return f"{target_date.strftime('%Y年%m月%d日')} (明天)"
        yesterday = today - timedelta(days=1)
        if target_date == yesterday:
            return f"{target_date.strftime('%Y年%m月%d日')} (昨天)"
        return target_date.strftime('%Y年%m月%d日')

    def _load_tasks(self):
        """加载任务"""
        # 清除现有卡片
        for widget in self.tasks_container.winfo_children():
            widget.destroy()
        self.task_cards.clear()

        # 获取当天的任务
        tasks = self.data_manager.get_tasks_by_date(self.current_date)

        # 排序：未完成优先，高优先级优先
        tasks.sort(key=lambda t: (
            t.status == "completed",
            {"high": 0, "medium": 1, "low": 2}[t.priority] if t.priority in ["high", "medium", "low"] else 1,
            t.title
        ))

        # 创建任务卡片
        for task in tasks:
            self._create_task_card(task)

        # 如果没有任务，显示提示
        if not tasks:
            empty_label = ttk.Label(
                self.tasks_container,
                text="今天没有任务",
                font=("Microsoft YaHei UI", 12),
                foreground="#999"
            )
            empty_label.pack(pady=50)

    def _create_task_card(self, task: Task):
        """创建任务卡片"""
        from ..components import TaskCard

        card = TaskCard(
            self.tasks_container,
            task,
            on_edit=self._on_task_edit,
            on_complete=lambda t=task: self._on_task_complete(t),
            on_delete=lambda t=task: self._on_task_delete(t)
        )
        card.pack(fill=tk.X, padx=5, pady=5)
        self.task_cards[task.id] = card

    def _prev_day(self):
        """前一天"""
        self.current_date -= timedelta(days=1)
        self.refresh()

    def _next_day(self):
        """后一天"""
        self.current_date += timedelta(days=1)
        self.refresh()

    def _go_today(self):
        """回到今天"""
        self.current_date = date.today()
        self.refresh()

    def _on_task_edit(self, task: Task):
        """编辑任务"""
        if self.on_task_edit:
            self.on_task_edit(task)

    def _on_task_complete(self, task: Task):
        """完成任务"""
        if self.on_task_complete:
            self.on_task_complete(task)

    def _on_task_delete(self, task: Task):
        """删除任务"""
        if self.on_task_delete:
            self.on_task_delete(task)

    def set_callbacks(self, on_edit, on_complete, on_delete):
        """设置回调函数"""
        self.on_task_edit = on_edit
        self.on_task_complete = on_complete
        self.on_task_delete = on_delete
