"""
周视图
"""
import tkinter as tk
from tkinter import ttk
from datetime import date, datetime, timedelta
from typing import List, Optional, Callable
from src.models import Task
from src.config import STATUS_LABELS


class WeeklyView(ttk.Frame):
    """周视图"""

    def __init__(self, parent, data_manager, **kwargs):
        """
        初始化周视图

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

        # 上一周按钮
        ttk.Button(
            toolbar,
            text="◀",
            command=self._prev_week,
            width=5
        ).pack(side=tk.LEFT, padx=(0, 5))

        # 日期标签
        self.date_label = ttk.Label(
            toolbar,
            text="",
            font=("Microsoft YaHei UI", 14, "bold")
        )
        self.date_label.pack(side=tk.LEFT, padx=5)

        # 下一周按钮
        ttk.Button(
            toolbar,
            text="▶",
            command=self._next_week,
            width=5
        ).pack(side=tk.LEFT, padx=5)

        # 本周按钮
        ttk.Button(
            toolbar,
            text="本周",
            command=self._go_this_week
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
        start_of_week, end_of_week = self._get_week_range(self.current_date)
        self.date_label.configure(
            text=f"{start_of_week.strftime('%m月%d日')} - {end_of_week.strftime('%m月%d日')}"
        )
        self._load_tasks()

    def _get_week_range(self, base_date: date) -> tuple[date, date]:
        """获取周的日期范围"""
        # 周一为一周的开始
        weekday = base_date.weekday()
        start_of_week = base_date - timedelta(days=weekday)
        end_of_week = start_of_week + timedelta(days=6)
        return start_of_week, end_of_week

    def _load_tasks(self):
        """加载任务"""
        # 清除现有卡片
        for widget in self.tasks_container.winfo_children():
            widget.destroy()
        self.task_cards.clear()

        # 获取周的任务
        start_of_week, end_of_week = self._get_week_range(self.current_date)
        tasks = self.data_manager.get_tasks_by_date_range(start_of_week, end_of_week)

        # 按日期分组
        tasks_by_date = {}
        for i in range(7):
            day_date = start_of_week + timedelta(days=i)
            tasks_by_date[day_date] = []

        for task in tasks:
            if task.due_date:
                try:
                    task_date = datetime.strptime(task.due_date, "%Y-%m-%d").date()
                    if task_date in tasks_by_date:
                        tasks_by_date[task_date].append(task)
                except Exception:
                    pass

        # 显示每天的任务
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        today = date.today()

        for i in range(7):
            day_date = start_of_week + timedelta(days=i)
            day_tasks = tasks_by_date[day_date]

            # 日期标签
            date_str = f"{weekdays[i]} {day_date.month}月{day_date.day}日"
            if day_date == today:
                date_str += " (今天)"

            day_label = ttk.Label(
                self.tasks_container,
                text=date_str,
                font=("Microsoft YaHei UI", 11, "bold"),
                background="#f5f5f5"
            )
            day_label.pack(anchor=tk.W, padx=10, pady=(15, 5))

            # 当天任务
            if day_tasks:
                for task in day_tasks:
                    self._create_task_card(task)
            else:
                empty_label = ttk.Label(
                    self.tasks_container,
                    text="  无任务",
                    font=("Microsoft YaHei UI", 9),
                    background="#f5f5f5",
                    foreground="#999"
                )
                empty_label.pack(anchor=tk.W, padx=10)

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
        card.pack(fill=tk.X, padx=5, pady=2)
        self.task_cards[task.id] = card

    def _prev_week(self):
        """上一周"""
        self.current_date -= timedelta(days=7)
        self.refresh()

    def _next_week(self):
        """下一周"""
        self.current_date += timedelta(days=7)
        self.refresh()

    def _go_this_week(self):
        """回到本周"""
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
