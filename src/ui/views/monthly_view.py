"""
月视图
"""
import tkinter as tk
from tkinter import ttk
from datetime import date, datetime, timedelta
from typing import List, Optional, Callable
from calendar import monthrange
from src.models import Task
from src.config import STATUS_LABELS


class MonthlyView(ttk.Frame):
    """月视图"""

    def __init__(self, parent, data_manager, **kwargs):
        """
        初始化月视图

        Args:
            parent: 父容器
            data_manager: 数据管理器
        """
        super().__init__(parent, **kwargs)
        self.data_manager = data_manager
        self.current_date = date.today()
        self.selected_date = None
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

        # 上一月按钮
        ttk.Button(
            toolbar,
            text="◀",
            command=self._prev_month,
            width=5
        ).pack(side=tk.LEFT, padx=(0, 5))

        # 日期标签
        self.date_label = ttk.Label(
            toolbar,
            text="",
            font=("Microsoft YaHei UI", 14, "bold")
        )
        self.date_label.pack(side=tk.LEFT, padx=5)

        # 下一月按钮
        ttk.Button(
            toolbar,
            text="▶",
            command=self._next_month,
            width=5
        ).pack(side=tk.LEFT, padx=5)

        # 本月按钮
        ttk.Button(
            toolbar,
            text="本月",
            command=self._go_this_month
        ).pack(side=tk.LEFT, padx=(5, 0))

        # 分割容器
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        # 日历部分
        calendar_frame = ttk.Frame(paned)
        paned.add(calendar_frame, weight=1)
        self._setup_calendar(calendar_frame)

        # 任务列表部分
        tasks_frame = ttk.Frame(paned)
        paned.add(tasks_frame, weight=2)
        self._setup_task_list(tasks_frame)

    def _setup_calendar(self, parent):
        """设置日历"""
        # 星期标题
        weekdays = ["日", "一", "二", "三", "四", "五", "六"]
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, pady=(0, 5))

        for wd in weekdays:
            label = ttk.Label(
                header_frame,
                text=wd,
                width=5,
                font=("Microsoft YaHei UI", 10, "bold")
            )
            label.pack(side=tk.LEFT, padx=1)

        # 日期网格
        self.calendar_grid = ttk.Frame(parent)
        self.calendar_grid.pack(fill=tk.BOTH, expand=True)

    def _setup_task_list(self, parent):
        """设置任务列表"""
        # 选中日期标签
        self.selected_date_label = ttk.Label(
            parent,
            text="选择日期查看任务",
            font=("Microsoft YaHei UI", 12, "bold")
        )
        self.selected_date_label.pack(pady=(0, 10))

        # 滚动条和画布
        scrollbar = ttk.Scrollbar(parent)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        canvas = tk.Canvas(parent, yscrollcommand=scrollbar.set, bg="#f5f5f5")
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=canvas.yview)

        # 任务列表容器（放在canvas中）
        self.tasks_container = tk.Frame(canvas, bg="#f5f5f5")
        canvas_window = canvas.create_window((0, 0), window=self.tasks_container, anchor="nw")

        # 更新滚动区域
        self.tasks_container.bind("<Configure>", lambda e: canvas.config(scrollregion=canvas.bbox("all")))

    def refresh(self):
        """刷新视图"""
        self.date_label.configure(text=self._format_month(self.current_date))
        self._load_calendar()

    def _format_month(self, target_date: date) -> str:
        """格式化月份"""
        today = date.today()
        if target_date.year == today.year and target_date.month == today.month:
            return f"{target_date.year}年{target_date.month}月 (本月)"
        return f"{target_date.year}年{target_date.month}月"

    def _load_calendar(self):
        """加载日历"""
        # 清除现有日期按钮
        for widget in self.calendar_grid.winfo_children():
            widget.destroy()

        # 获取月份信息
        year = self.current_date.year
        month = self.current_date.month
        first_weekday, days_in_month = monthrange(year, month)

        today = date.today()

        # 添加上个月的日期
        prev_month_days = monthrange(year, month - 1)[1] if month > 1 else monthrange(year - 1, 12)[1]
        for i in range(first_weekday):
            day_num = prev_month_days - first_weekday + i + 1
            self._create_day_button(day_num, True)

        # 添加本月日期
        self.day_buttons = {}
        for day in range(1, days_in_month + 1):
            is_today = (year == today.year and month == today.month and day == today.day)
            self._create_day_button(day, False, is_today, day)

        # 添加下个月的日期
        total_cells = 42  # 6行 x 7列
        remaining = total_cells - first_weekday - days_in_month
        for i in range(remaining):
            self._create_day_button(i + 1, True)

    def _create_day_button(self, day_num: int, is_other_month: bool, is_today: bool = False,
                           actual_day: int = None):
        """创建日期按钮"""
        btn = tk.Button(
            self.calendar_grid,
            text=str(day_num),
            width=5,
            height=2,
            state=tk.DISABLED if is_other_month else tk.NORMAL,
            background="#e0e0e0" if is_other_month else ("#4CAF50" if is_today else "white"),
            foreground="#999" if is_other_month else ("white" if is_today else "black"),
            font=("Microsoft YaHei UI", 10, "bold" if is_today else "normal")
        )

        if not is_other_month and actual_day:
            btn.configure(
                command=lambda d=actual_day: self._on_date_click(d)
            )
            self.day_buttons[actual_day] = btn

        btn.pack(side=tk.LEFT, padx=1, pady=1)

    def _on_date_click(self, day: int):
        """日期点击"""
        self.selected_date = date(self.current_date.year, self.current_date.month, day)
        self.selected_date_label.configure(
            text=f"{self.selected_date.month}月{self.selected_date.day}日的任务"
        )
        self._load_tasks_for_date(self.selected_date)

        # 更新按钮样式
        for day_num, btn in self.day_buttons.items():
            if day_num == day:
                btn.configure(background="#2196F3", foreground="white")
            else:
                today = date.today()
                is_today = (self.current_date.year == today.year and
                           self.current_date.month == today.month and
                           day_num == today.day)
                btn.configure(
                    background="#4CAF50" if is_today else "white",
                    foreground="white" if is_today else "black"
                )

    def _load_tasks_for_date(self, target_date: date):
        """加载指定日期的任务"""
        # 清除现有任务
        for widget in self.tasks_container.winfo_children():
            widget.destroy()
        self.task_cards.clear()

        # 获取当天的任务
        tasks = self.data_manager.get_tasks_by_date(target_date)

        # 创建任务卡片
        if tasks:
            for task in tasks:
                self._create_task_card(task)
        else:
            empty_label = ttk.Label(
                self.tasks_container,
                text="这一天没有任务",
                font=("Microsoft YaHei UI", 12),
                background="#f5f5f5",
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

    def _prev_month(self):
        """上一月"""
        if self.current_date.month == 1:
            self.current_date = date(self.current_date.year - 1, 12, 1)
        else:
            self.current_date = date(self.current_date.year, self.current_date.month - 1, 1)
        self.refresh()

    def _next_month(self):
        """下一月"""
        if self.current_date.month == 12:
            self.current_date = date(self.current_date.year + 1, 1, 1)
        else:
            self.current_date = date(self.current_date.year, self.current_date.month + 1, 1)
        self.refresh()

    def _go_this_month(self):
        """回到本月"""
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
            if self.selected_date:
                self._load_tasks_for_date(self.selected_date)

    def _on_task_delete(self, task: Task):
        """删除任务"""
        if self.on_task_delete:
            self.on_task_delete(task)
            if self.selected_date:
                self._load_tasks_for_date(self.selected_date)

    def set_callbacks(self, on_edit, on_complete, on_delete):
        """设置回调函数"""
        self.on_task_edit = on_edit
        self.on_task_complete = on_complete
        self.on_task_delete = on_delete
